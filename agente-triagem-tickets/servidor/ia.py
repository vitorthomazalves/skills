"""Chamadas à API do Claude e busca na Base de Conhecimento da Senior."""
import json, re, time, urllib.parse, urllib.request, urllib.error, html

ANTHROPIC = "https://api.anthropic.com/v1/messages"
SENIOR = "https://suporte.senior.com.br/api/v2/help_center/articles/search.json"


def claude(chave, modelo, sistema, mensagem, max_tokens=1500):
    corpo = {"model": modelo, "max_tokens": max_tokens, "system": sistema,
             "messages": [{"role": "user", "content": mensagem}]}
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


def busca_senior(termos, por_termo=3, max_total=4):
    vistos, saida = set(), []
    for termo in termos[:2]:
        url = SENIOR + "?" + urllib.parse.urlencode({"query": termo, "locale": "pt-br", "per_page": str(por_termo)})
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": "application/json"}), timeout=30) as r:
                d = json.loads(r.read().decode("utf-8"))
        except Exception:
            continue
        for a in d.get("results", []):
            if a.get("id") in vistos:
                continue
            vistos.add(a.get("id"))
            saida.append({"titulo": a.get("title", ""), "url": a.get("html_url", ""),
                          "trecho": limpa_html(a.get("body", ""))[:1500]})
            if len(saida) >= max_total:
                return saida
    return saida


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
