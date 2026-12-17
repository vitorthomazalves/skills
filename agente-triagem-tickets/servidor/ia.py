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
