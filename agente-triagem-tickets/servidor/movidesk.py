"""Acesso à API pública do Movidesk (respeitando o limite de 10 requisições por minuto)."""
import json, time, urllib.parse, urllib.request, urllib.error

BASE = "https://api.movidesk.com/public/v1"
INTERVALO = 7  # segundos entre chamadas: 10 por minuto no máximo


class Movidesk:
    def __init__(self, token, log):
        self.token = token
        self.log = log
        self._ultima = 0.0

    def _esperar(self):
        falta = INTERVALO - (time.time() - self._ultima)
        if falta > 0:
            time.sleep(falta)
        self._ultima = time.time()

    def _chamar(self, metodo, recurso, params=None, corpo=None):
        q = {"token": self.token}
        q.update(params or {})
        url = f"{BASE}/{recurso}?" + urllib.parse.urlencode(q, safe="$,'()/", quote_via=urllib.parse.quote)
        dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
        for tentativa in range(2):
            self._esperar()
            req = urllib.request.Request(url, data=dados, method=metodo, headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    txt = r.read().decode("utf-8")
                    return json.loads(txt) if txt.strip() else None
            except urllib.error.HTTPError as e:
                msg = e.read().decode("utf-8", "replace")[:500]
                if e.code == 429 and tentativa == 0:
                    espera = int(e.headers.get("retry-after", "60"))
                    self.log(f"Movidesk 429: aguardando {espera}s")
                    time.sleep(espera)
                    continue
                raise RuntimeError(f"Movidesk {metodo} {recurso} -> HTTP {e.code}: {msg}")
        raise RuntimeError(f"Movidesk {metodo} {recurso}: sem resposta")

    # --- leituras ---
    def tickets_novos(self, desde_iso, limite=50):
        sel = "id,subject,status,baseStatus,urgency,category,serviceFull,serviceFirstLevel,serviceSecondLevel,serviceThirdLevel,createdDate,ownerTeam"
        exp = "owner($select=id,businessName),clients($select=businessName;$expand=organization($select=businessName)),actions($select=id,type,description,createdDate;$expand=createdBy($select=businessName))"
        filtro = f"(baseStatus eq 'New' or baseStatus eq 'InAttendance') and createdDate ge {desde_iso}"
        return self._chamar("GET", "tickets", {"$select": sel, "$expand": exp, "$filter": filtro,
                                               "$orderby": "createdDate", "$top": str(limite)}) or []

    def ticket_completo(self, tid):
        """Um ticket com tudo o que a triagem usa (para --ticket N, de qualquer status)."""
        sel = "id,subject,status,baseStatus,urgency,category,serviceFull,serviceFirstLevel,serviceSecondLevel,serviceThirdLevel,createdDate,ownerTeam"
        exp = "owner($select=id,businessName),clients($select=businessName;$expand=organization($select=businessName)),actions($select=id,type,description,htmlDescription,createdDate;$expand=attachments,createdBy($select=businessName)),customFieldValues($expand=items)"
        return self._chamar("GET", "tickets", {"id": str(tid), "$select": sel, "$expand": exp})

    def tickets_atualizados(self, desde_iso, top, skip):
        """Para o histórico de casos parecidos (qualquer status)."""
        sel = "id,subject,status,createdDate,lastUpdate,serviceFirstLevel,serviceSecondLevel,serviceThirdLevel"
        exp = ("owner($select=businessName),clients($select=businessName;$expand=organization($select=businessName)),"
               "actions($select=id,type,description,createdDate;$expand=createdBy($select=businessName)),"
               "customFieldValues($expand=items)")
        return self._chamar("GET", "tickets", {"$select": sel, "$expand": exp, "$filter": f"lastUpdate ge {desde_iso}",
                                               "$orderby": "lastUpdate", "$top": str(top), "$skip": str(skip)}) or []

    def ticket(self, tid):
        exp = "owner($select=id,businessName),actions($select=id,type,createdDate)"
        return self._chamar("GET", "tickets", {"id": str(tid), "$select": "id,ownerTeam,baseStatus", "$expand": exp})

    def abertos_do_analista(self, pessoa_id):
        # carga = só status Novo, Aberto e Em atendimento (regra do Vitor, 17/12/2026)
        filtro = (f"owner/id eq '{pessoa_id}' and (status eq 'Novo' or status eq 'Aberto' "
                  f"or status eq 'Em atendimento')")
        r = self._chamar("GET", "tickets", {"$select": "id", "$filter": filtro, "$top": "1000"}) or []
        return len(r)

    def pessoas_agentes(self):
        return self._chamar("GET", "persons", {"$select": "id,businessName,profileType,isActive,teams",
                                               "$filter": "profileType ne 2", "$top": "500"}) or []

    def ultimo_time_do_analista(self, pessoa_id):
        r = self._chamar("GET", "tickets", {"$select": "id,ownerTeam", "$filter": f"owner/id eq '{pessoa_id}'",
                                            "$orderby": "id desc", "$top": "1"}) or []
        return r[0].get("ownerTeam") if r else None

    # --- escrita ---
    def atualizar(self, tid, corpo):
        return self._chamar("PATCH", "tickets", {"id": str(tid)}, corpo)
