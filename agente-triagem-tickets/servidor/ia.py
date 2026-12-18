"""Chamadas à API do Claude e busca na Base de Conhecimento da Senior."""
import json, re, time, urllib.parse, urllib.request, urllib.error, html

ANTHROPIC = "https://api.anthropic.com/v1/messages"
SENIOR = "https://suporte.senior.com.br/api/v2/help_center/articles/search.json"


def claude(chave, modelo, sistema, mensagem, max_tokens=1500):
    # mensagem: texto, lista de blocos (texto + imagens) ou lista de mensagens {"role", "content"}
    if isinstance(mensagem, list) and mensagem and isinstance(mensagem[0], dict) and "role" in mensagem[0]:
        mensagens = mensagem
    else:
        mensagens = [{"role": "user", "content": mensagem}]
    corpo = {"model": modelo, "max_tokens": max_tokens, "system": sistema, "messages": mensagens}
    req = urllib.request.Request(ANTHROPIC, data=json.dumps(corpo).encode("utf-8"), method="POST", headers={
        "x-api-key": chave, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    for tentativa in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.loads(r.read().decode("utf-8"))
                texto = "".join(b.get("text", "") for b in d.get("content", []) if b.get("type") == "text")
                if not texto.strip():
                    raise RuntimeError(f"Claude sem texto (stop_reason={d.get('stop_reason')})")
                return texto, d.get("usage", {})
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:400]
            if e.code in (429, 500, 529) and tentativa < 2:
                time.sleep(10 * (tentativa + 1))
                continue
            raise RuntimeError(f"Claude API HTTP {e.code}: {msg}")
    raise RuntimeError("Claude API: sem resposta")


def json_da_resposta(texto):
    m = re.search(r"\{.*\}", texto, re.S)
    if not m:
        raise ValueError("resposta sem JSON")
    return json.loads(m.group(0))


def limpa_html(t):
    t = re.sub(r"<[^>]+>", " ", t or "")
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def _busca(termo, por_pagina):
    url = SENIOR + "?" + urllib.parse.urlencode({"query": termo, "locale": "pt-br", "per_page": str(por_pagina)})
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "triagem-informaction"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8")).get("results", [])


# Artigos aceitos quando o cliente usa o ERP MEGA: título com "MEGA" ou temas gerais de atendimento.
# Os demais ("ERP - ...", "ERP – ...", HCM, GKO, Gestão Empresarial...) são de outros produtos da Senior.
GERAIS_MEGA = ("plataforma de atendimento",)


def artigo_do_mega(titulo):
    t = titulo.lower()
    return "mega" in t or t.startswith(GERAIS_MEGA)


def busca_senior(termos, contexto="", max_total=6, log=print, produto="MEGA"):
    """Busca artigos na Base de Conhecimento da Senior para cada termo (até 4) e junta os resultados
    pela posição em cada busca (quem aparece no topo de várias buscas sobe), com bônus para artigos
    do ERP MEGA e para títulos com palavras do ticket."""
    from historico import tokens
    alvo = set(tokens(contexto + " " + " ".join(termos)))
    achados = {}
    for termo in [t for t in termos if t and t.strip()][:4]:
        mega = produto == "MEGA"
        for tentativa in (("ERP MEGA " + termo, termo) if mega else (termo,)):
            try:
                res = _busca(tentativa, 8)
            except Exception as e:
                log(f"busca na Senior falhou para '{tentativa[:40]}' ({type(e).__name__})")
                res = []
            if mega:
                descartados = [a.get("title", "") for a in res if not artigo_do_mega(a.get("title", ""))]
                res = [a for a in res if artigo_do_mega(a.get("title", ""))]
                if descartados:
                    log(f"artigos de outro produto descartados: " + " | ".join(d[:50] for d in descartados[:4]))
            for pos, a in enumerate(res):
                aid = a.get("id")
                if aid not in achados:
                    titulo = a.get("title", "")
                    achados[aid] = {"titulo": titulo, "url": a.get("html_url", ""),
                                    "trecho": limpa_html(a.get("body", ""))[:2500],
                                    "nota": (0.15 if "mega" in titulo.lower() else 0)
                                            + 0.02 * len(alvo & set(tokens(titulo)))}
                achados[aid]["nota"] += 1.0 / (2 + pos)
            if res:
                break  # já achou artigos do produto; não precisa da segunda forma do termo
    melhores = sorted(achados.values(), key=lambda x: -x["nota"])[:max_total]
    return [{k: v for k, v in a.items() if k != "nota"} for a in melhores]


# ---------- prints do ticket ----------
TIPOS_IMG = {"image/png", "image/jpeg", "image/gif", "image/webp"}
MAX_BYTES = 4_500_000


def _baixar(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 triagem-informaction"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        tipo = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        dados = r.read(MAX_BYTES + 1)
    return tipo, dados


def _tipo_por_bytes(b):
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if b[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "image/webp"
    return ""


def imagens_do_ticket(acoes, token, subdominio="informaction", maximo=3, log=print):
    """Baixa até `maximo` prints das ações (imagens no texto e anexos de imagem).
    Devolve blocos de imagem no formato da API do Claude."""
    import base64
    urls = []
    for a in acoes:
        desc = str(a.get("htmlDescription") or a.get("description") or "")
        for src in re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', desc, re.I):
            src = html.unescape(src)
            if src.startswith("data:image/"):
                urls.append(src)
            elif src.startswith("/"):
                urls.append(f"https://{subdominio}.movidesk.com{src}")
            elif src.startswith("http"):
                urls.append(src)
        for anexo in a.get("attachments") or []:
            nome = (anexo.get("fileName") or "").lower()
            if nome.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")) and anexo.get("path"):
                p = anexo["path"]
                urls.append(p if p.startswith("http") else
                            f"https://api.movidesk.com/public/v1/storage/download?token={token}&id={urllib.parse.quote(p)}")
    blocos, vistos = [], set()
    for u in urls:
        if len(blocos) >= maximo or u in vistos:
            continue
        vistos.add(u)
        try:
            if u.startswith("data:image/"):
                cab, b64 = u.split(",", 1)
                tipo = cab[5:].split(";")[0]
                dados = base64.b64decode(b64)
            else:
                tipo, dados = _baixar(u)
            tipo = tipo if tipo in TIPOS_IMG else _tipo_por_bytes(dados)
            if tipo not in TIPOS_IMG or len(dados) > MAX_BYTES or len(dados) < 2000:
                continue
            blocos.append({"type": "image", "source": {"type": "base64", "media_type": tipo,
                                                       "data": base64.b64encode(dados).decode("ascii")}})
        except Exception as e:
            log(f"print não baixado ({type(e).__name__}: {str(e)[:80].replace(token, '***')})")
    return blocos
