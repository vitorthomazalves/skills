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


def imagens_do_ticket(acoes, token, subdominio="informaction", maximo=5, log=print):
    """Baixa os prints das mensagens do cliente (imagens no texto e anexos de imagem).
    Descarta ícones pequenos e imagens que se repetem em mais de uma mensagem (logo da assinatura).
    Devolve blocos para a API do Claude: um texto "Print N (mensagem M, hh:mm)" antes de cada imagem."""
    import base64, hashlib
    candidatos = []  # (indice_da_mensagem, hora, url)
    for n, a in enumerate(acoes, 1):
        hora = str(a.get("createdDate", ""))[11:16]
        desc = str(a.get("htmlDescription") or a.get("description") or "")
        for src in re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', desc, re.I):
            src = html.unescape(src)
            if src.startswith("/"):
                src = f"https://{subdominio}.movidesk.com{src}"
            if src.startswith(("http", "data:image/")):
                candidatos.append((n, hora, src))
        for anexo in a.get("attachments") or []:
            nome = (anexo.get("fileName") or "").lower()
            if nome.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")) and anexo.get("path"):
                p = anexo["path"]
                candidatos.append((n, hora, p if p.startswith("http") else
                                   f"https://api.movidesk.com/public/v1/storage/download?token={token}&id={urllib.parse.quote(p)}"))
    msgs_do_link = {}
    for n, _, u in candidatos:
        msgs_do_link.setdefault(u, set()).add(n)
    baixados, vistos = [], set()
    for n, hora, u in candidatos:
        if u in vistos or len(vistos) >= 20:
            continue
        vistos.add(u)
        if len(msgs_do_link[u]) > 1:   # mesmo link em várias mensagens = assinatura
            continue
        try:
            if u.startswith("data:image/"):
                cab, b64 = u.split(",", 1)
                tipo, dados = cab[5:].split(";")[0], base64.b64decode(b64)
            else:
                tipo, dados = _baixar(u)
            tipo = tipo if tipo in TIPOS_IMG else _tipo_por_bytes(dados)
            if tipo in TIPOS_IMG and 6000 <= len(dados) <= MAX_BYTES:
                baixados.append((n, hora, tipo, dados, hashlib.sha1(dados).hexdigest()))
        except Exception as e:
            log(f"print não baixado ({type(e).__name__}: {str(e)[:80].replace(token, '***')})")
    em_mensagens = {}
    for n, _, _, _, h in baixados:
        em_mensagens.setdefault(h, set()).add(n)
    blocos, usados = [], set()
    for n, hora, tipo, dados, h in baixados:
        if h in usados or len(em_mensagens[h]) > 1:   # repetida em várias mensagens = assinatura
            continue
        usados.add(h)
        k = len(usados)
        blocos.append({"type": "text", "text": f"Print {k} (mensagem {n} do cliente, {hora}):"})
        blocos.append({"type": "image", "source": {"type": "base64", "media_type": tipo,
                                                   "data": base64.b64encode(dados).decode("ascii")}})
        if k >= maximo:
            break
    return blocos


CITACAO = re.compile(r"(Em (seg|ter|qua|qui|sex|s[áa]b|dom)[^\n]{0,120}?escreveu:|On [^\n]{0,120}?wrote:|-{2,} ?Mensagem original|De: .{0,80}Enviad[oa]:)", re.I)


def texto_do_cliente(desc_html):
    """Texto de uma mensagem sem o e-mail citado abaixo dela."""
    t = limpa_html(desc_html)
    m = CITACAO.search(t)
    return (t[:m.start()] if m else t).strip()


# ---------- anexos que não são imagem (docx, txt, log, json...) ----------
EXT_TEXTO = (".txt", ".log", ".json", ".xml", ".csv", ".sql", ".trc")
LINHA_ERRO = re.compile(r"(erro|error|exception|ora-\d+|falha|fail|mismatch|invalid|inválid)", re.I)


def _texto_util(txt, limite=3500):
    """Início do arquivo + as linhas que parecem erro (traces costumam ser longos)."""
    txt = txt.replace("\r", "")
    cabeca = txt[:1500]
    erros = [l.strip()[:400] for l in txt.split("\n") if LINHA_ERRO.search(l)]
    vistos, uteis = set(), []
    for l in erros:
        if l not in vistos and l not in cabeca:
            vistos.add(l)
            uteis.append(l)
    return (cabeca + ("\n[linhas com erro]\n" + "\n".join(uteis[:25]) if uteis else ""))[:limite]


def anexos_do_ticket(acoes, token, log=print, max_arquivos=4):
    """Lê os anexos do relato do cliente que não são imagem.
    Devolve (textos, imagens): textos = ["Anexo nome: conteúdo"], imagens = blocos de imagem de dentro de .docx."""
    import base64, io, zipfile
    textos, imagens = [], []
    lidos = 0
    for a in acoes:
        for ax in a.get("attachments") or []:
            nome = ax.get("fileName") or ""
            low = nome.lower()
            if lidos >= max_arquivos or not ax.get("path") or not (low.endswith(".docx") or low.endswith(EXT_TEXTO)):
                continue
            url = f"https://api.movidesk.com/public/v1/storage/download?token={token}&id={urllib.parse.quote(ax['path'])}"
            try:
                _, dados = _baixar(url)
                lidos += 1
                if low.endswith(".docx"):
                    z = zipfile.ZipFile(io.BytesIO(dados))
                    xml = z.read("word/document.xml").decode("utf-8", "replace")
                    xml = re.sub(r"</w:p>", "\n", xml)
                    texto = html.unescape(re.sub(r"<[^>]+>", "", xml)).strip()
                    if texto:
                        textos.append(f"Anexo {nome}: {texto[:3000]}")
                    for mid in [n for n in z.namelist() if n.startswith("word/media/")][:3]:
                        b = z.read(mid)
                        tipo = _tipo_por_bytes(b)
                        if tipo in TIPOS_IMG and 6000 <= len(b) <= MAX_BYTES:
                            imagens.append({"type": "text", "text": f"Imagem dentro do anexo {nome}:"})
                            imagens.append({"type": "image", "source": {"type": "base64", "media_type": tipo,
                                                                        "data": base64.b64encode(b).decode("ascii")}})
                else:
                    try:
                        txt = dados.decode("utf-8")
                    except UnicodeDecodeError:
                        txt = dados.decode("latin-1", "replace")
                    textos.append(f"Anexo {nome}: {_texto_util(txt)}")
            except Exception as e:
                log(f"anexo {nome} não lido ({type(e).__name__}: {str(e)[:60].replace(token, '***')})")
    return textos, imagens
