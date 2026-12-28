"""Histórico local dos tickets do Movidesk para achar casos parecidos.

Guarda em historico.json os tickets atualizados nos últimos DIAS dias (qualquer status), com o
relato do cliente e as respostas públicas da equipe. Atualiza de forma incremental (lastUpdate)
e busca parecidos por palavras em comum (pesadas pela raridade) e códigos de erro (ORA-20001...).

Carga inicial manual (alguns minutos):  python3 historico.py --carregar
"""
import datetime as dt, json, math, os, re, unicodedata
from collections import Counter

from ia import limpa_html

DIAS = 90
CAMPO_ISSUE = 210599            # campo "ISSUE" do Movidesk (correção da Senior que resolve o caso)
CAMPO_CHAMADO_SENIOR = 210600   # campo "Chamado Produtora" (ticket aberto na Senior)


def campo(t, cid):
    """Valor de um campo personalizado do ticket (texto ou item de lista)."""
    for c in t.get("customFieldValues") or []:
        if str(c.get("customFieldId")) == str(cid):
            v = c.get("value")
            if not v and c.get("items"):
                v = ", ".join(str(i.get("customFieldItem") or "") for i in c["items"] if i.get("customFieldItem"))
            return str(v or "").strip()
    return ""
POR_PAGINA = 200
MARCAS_IA = ("[Sugestão de resposta gerada por IA", "[Retorno da Senior registrado por IA", "TRIAGEM AUTOMÁTICA",
             "[Segunda sugestão de resposta gerada por IA", "Sua solicitação já passou pela triagem")

STOP = set("""
para pelo pela pelos pelas como mais mas porem porém quando onde qual quais esse essa esses essas este esta estes estas
isso isto aquele aquela aqui sobre entre ainda após apos antes depois tambem também favor gentileza poderia podem pode
preciso precisamos estamos estão estao esta está seria sendo sido temos tenho tem foram fazer feito sistema mega erp
cliente clientes usuario usuário usuarios usuários bom boa dia tarde noite obrigado obrigada atenciosamente prezados
prezado segue seguem abaixo acima anexo print erro erros mensagem problema problemas chamado ticket verificar
verificação verificacao analisar analise análise ajuda ajudar nossa nosso nossos nossas vocês voces você voce desde
apenas mesmo mesma todos todas cada outro outra outros outras algum alguma nenhum nenhuma
""".split())


def normaliza(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def tokens(texto):
    t = normaliza(texto)
    codigos = re.findall(r"\b[a-z]{2,5}-\d{3,6}\b", t)          # ora-20001, rej-123...
    palavras = [w for w in re.findall(r"[a-z][a-z0-9_]{3,}", t) if w not in STOP]
    return codigos + palavras


class Historico:
    def __init__(self, md, arquivo, log):
        self.md, self.arquivo, self.log = md, arquivo, log
        self.dados = {"sync": None, "tickets": {}}
        if os.path.exists(arquivo):
            try:
                self.dados = json.load(open(arquivo, encoding="utf-8"))
            except Exception as e:
                log(f"histórico ilegível ({e}); recarregando")

    # ---------- atualização ----------
    def _resumo(self, t):
        todas = sorted(t.get("actions") or [], key=lambda a: str(a.get("createdDate", "")))
        ia = [a for a in todas if any(m in str(a.get("description") or "") for m in MARCAS_IA[:4])]
        nota_ia = " | ".join(limpa_html(x.get("description"))[:700] for x in ia[:3])[:1800]
        acoes = [a for a in todas if not any(m in str(a.get("description") or "") for m in MARCAS_IA)]
        clientes = {normaliza(c.get("businessName")) for c in (t.get("clients") or [])}
        org = ""
        if t.get("clients"):
            c0 = t["clients"][0]
            org = ((c0.get("organization") or {}).get("businessName")) or c0.get("businessName") or ""
        relato = limpa_html(acoes[0].get("description")) if acoes else ""
        autor0 = normaliza(((acoes[0].get("createdBy") or {}).get("businessName"))) if acoes else ""
        respostas = []
        for a in acoes[1:]:
            if a.get("type") != 2:
                continue
            autor = (a.get("createdBy") or {}).get("businessName") or ""
            if normaliza(autor) in clientes or normaliza(autor) == autor0:
                continue
            txt = limpa_html(a.get("description"))
            if txt:
                respostas.append({"autor": autor, "data": str(a.get("createdDate", ""))[:10], "texto": txt[:900]})
        return {"id": t["id"], "assunto": t.get("subject") or "", "cliente": org, "status": t.get("status") or "",
                "servico": " › ".join(x for x in (t.get("serviceThirdLevel"), t.get("serviceSecondLevel"),
                                                  t.get("serviceFirstLevel")) if x),
                "criado": str(t.get("createdDate", ""))[:10], "atualizado": str(t.get("lastUpdate", "")),
                "responsavel": (t.get("owner") or {}).get("businessName") or "",
                "relato": relato[:1500], "nota_ia": nota_ia, "respostas": respostas[-4:],
                "issue": campo(t, CAMPO_ISSUE)[:80], "chamado_senior": campo(t, CAMPO_CHAMADO_SENIOR)[:40]}

    def atualizar(self):
        agora = dt.datetime.now(dt.timezone.utc)
        limite = agora - dt.timedelta(days=DIAS)
        if self.dados.get("sync"):
            desde = dt.datetime.fromisoformat(self.dados["sync"]) - dt.timedelta(minutes=10)
        else:
            desde = limite
            self.log(f"histórico: carga inicial dos últimos {DIAS} dias (alguns minutos)")
        desde_iso = desde.strftime("%Y-%m-%dT%H:%M:%S.00z")
        n, skip = 0, 0
        while True:
            lote = self.md.tickets_atualizados(desde_iso, POR_PAGINA, skip)
            for t in lote:
                self.dados["tickets"][str(t["id"])] = self._resumo(t)
            n += len(lote)
            if len(lote) < POR_PAGINA:
                break
            skip += POR_PAGINA
        corte = limite.strftime("%Y-%m-%d")
        self.dados["tickets"] = {k: v for k, v in self.dados["tickets"].items() if v.get("atualizado", "")[:10] >= corte}
        self.dados["sync"] = agora.isoformat()
        tmp = self.arquivo + ".tmp"
        json.dump(self.dados, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
        os.replace(tmp, self.arquivo)
        self.log(f"histórico: {n} tickets atualizados; {len(self.dados['tickets'])} na base")

    # ---------- busca ----------
    def parecidos(self, texto, cliente="", excluir_id=None, criado_ate=None, max_casos=5):
        base = [v for k, v in self.dados["tickets"].items()
                if str(k) != str(excluir_id) and (not criado_ate or v.get("criado", "") <= criado_ate)]
        if not base:
            return []
        docs = {v["id"]: Counter(tokens(" ".join([v["assunto"], v["assunto"], v["relato"], v.get("nota_ia", ""), v.get("issue", "")]
                                                 + [r["texto"] for r in v["respostas"]]))) for v in base}
        df = Counter()
        for c in docs.values():
            df.update(set(c))
        n = len(docs)
        alvo = set(tokens(texto))
        cli = normaliza(cliente)
        notas = []
        for v in base:
            comuns = alvo & set(docs[v["id"]])
            if not comuns:
                continue
            s = sum(math.log(n / df[w]) * (3 if "-" in w else 1) for w in comuns if df[w] < n * 0.2)
            if cli and normaliza(v["cliente"]) == cli:
                s *= 1.3
            if s > 0:
                notas.append((s, v))
        notas.sort(key=lambda x: -x[0])
        if not notas:
            return []
        melhor = notas[0][0]
        return [v for s, v in notas[:max_casos] if s >= melhor * 0.35]


def _do_cliente(self, cliente, dias=30, excluir_id=None):
    cli = normaliza(cliente)
    if not cli:
        return []
    corte = (dt.date.today() - dt.timedelta(days=dias)).isoformat()
    res = [v for k, v in self.dados["tickets"].items()
           if str(k) != str(excluir_id) and normaliza(v.get("cliente")) == cli and v.get("criado", "") >= corte]
    return sorted(res, key=lambda v: v.get("criado", ""), reverse=True)


Historico.do_cliente = _do_cliente


def formata_casos(casos):
    blocos = []
    for c in casos:
        resp = "\n".join(f"  - {r['autor']} ({r['data']}): {r['texto']}" for r in c["respostas"]) or "  (sem resposta pública da equipe)"
        extra = ""
        if c.get("issue"):
            extra += f"ISSUE (correção da Senior que resolveu o caso): {c['issue']}\n"
        if c.get("chamado_senior"):
            extra += f"Chamado na Senior: #{c['chamado_senior']}\n"
        blocos.append(f"#{c['id']} | {c['cliente']} | aberto {c['criado']} | {c['status']} | responsável {c['responsavel']}\n" + extra +
                      f"Assunto: {c['assunto']}\nServiço: {c['servico']}\nRelato: {c['relato'][:800]}\n"
                      + (f"Leitura anterior da IA (inclui o erro dos prints): {c['nota_ia'][:700]}\n" if c.get("nota_ia") else "")
                      + f"Respostas da equipe:\n{resp}")
    return "\n\n".join(blocos)


if __name__ == "__main__":
    import sys
    from triagem import CFG, log
    from movidesk import Movidesk
    h = Historico(Movidesk(CFG["MOVIDESK_TOKEN"], log), os.path.join(os.path.dirname(os.path.abspath(__file__)), "historico.json"), log)
    if "--carregar" in sys.argv:
        h.dados = {"sync": None, "tickets": {}}
    h.atualizar()
