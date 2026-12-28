"""Base de conhecimento da própria InformAction no Movidesk (artigos em informaction.movidesk.com/kb).

Mantém em kb.json uma cópia dos artigos publicados (título, texto e HTML), atualizando uma vez por dia
só os que mudaram, e acha o artigo do mesmo cenário do ticket.
"""
import datetime as dt, json, os, re

from historico import tokens
from ia import limpa_html

SUBDOMINIO = "informaction"


class BaseInformAction:
    def __init__(self, md, arquivo, log):
        self.md, self.arquivo, self.log = md, arquivo, log
        try:
            self.dados = json.load(open(arquivo, encoding="utf-8"))
        except Exception:
            self.dados = {"sync": "", "artigos": {}}

    def atualizar(self, forcar=False):
        hoje = dt.date.today().isoformat()
        if self.dados.get("sync", "")[:10] == hoje and not forcar:
            return
        lista, pagina = [], 0
        while True:
            r = self.md._chamar("GET", "kb/article", {"pageSize": "100", "page": str(pagina), "status": "1"}) or {}
            itens = r.get("items") or []
            lista += itens
            if len(itens) < 100:
                break
            pagina += 1
        ids = set()
        for it in lista:
            aid = str(it["id"])
            ids.add(aid)
            atual = self.dados["artigos"].get(aid)
            if atual and atual.get("atualizado") == it.get("updatedAt"):
                continue
            try:
                a = self.md._chamar("GET", f"article/{aid}") or {}
            except Exception as e:
                # alguns artigos listados não abrem pela API (404); ficam só com o título e são tentados no dia seguinte
                self.log(f"base InformAction: artigo {aid} sem conteúdo pela API ({str(e)[:60]})")
                a, it = {}, dict(it, updatedAt=None)
            html_ = a.get("contentHtml") or ""
            self.dados["artigos"][aid] = {
                "id": int(aid), "titulo": a.get("title") or it.get("title") or "", "slug": a.get("slug") or "",
                "categorias": [c.get("name") for c in (a.get("categories") or []) if c.get("name")],
                "atualizado": it.get("updatedAt"), "texto": limpa_html(html_)[:20000], "html": html_}
        self.dados["artigos"] = {k: v for k, v in self.dados["artigos"].items() if k in ids}
        self.dados["sync"] = dt.datetime.now().isoformat()
        tmp = self.arquivo + ".tmp"
        json.dump(self.dados, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
        os.replace(tmp, self.arquivo)
        self.log(f"base InformAction: {len(self.dados['artigos'])} artigos")

    def link(self, a):
        return f"https://{SUBDOMINIO}.movidesk.com/kb/article/{a['id']}/{a['slug']}"

    def pertinentes(self, texto, maximo=2):
        alvo = set(tokens(texto))
        notas = []
        for a in self.dados.get("artigos", {}).values():
            no_titulo = alvo & set(tokens(a["titulo"]))
            no_texto = alvo & set(tokens(a["texto"][:8000]))
            codigos = [w for w in no_texto if "-" in w]
            s = 3 * len(no_titulo) + len(no_texto) + 4 * len(codigos)
            if len(no_titulo) >= 2 or (no_titulo and len(no_texto) >= 6) or codigos:
                notas.append((s, a))
        notas.sort(key=lambda x: -x[0])
        return [a for _, a in notas[:maximo]]

    def formata(self, artigos):
        return "\n\n".join(f"[InformAction {a['id']}] {a['titulo']}\nLink: {self.link(a)}\n"
                           f"Atualizado em: {str(a.get('atualizado') or '')[:10] or 'desconhecido'}\n{a['texto'][:6000]}"
                           for a in artigos)

    @staticmethod
    def aviso_idade(a, dias=365):
        """Aviso para artigo sem revisão há mais de `dias` (o conteúdo pode ter ficado desatualizado)."""
        d = str(a.get("atualizado") or "")[:10]
        try:
            idade = (dt.date.today() - dt.date.fromisoformat(d)).days
        except ValueError:
            return ""
        return (f" (artigo sem revisão desde {d[8:10]}/{d[5:7]}/{d[:4]}: conferir se continua válido)"
                if idade > dias else "")


def html_para_copiar(html_, limite=45000):
    """HTML do artigo sem scripts, estilos e atributos de evento, para colar na nota interna."""
    h = re.sub(r"(?is)<(script|style|iframe)[^>]*>.*?</\1>", "", html_ or "")
    h = re.sub(r"(?i)\son\w+\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)", "", h)
    h = re.sub(r"(?i)javascript:", "", h)
    h = re.sub(r"(?i)\s(class|data-[\w-]+|id)\s*=\s*(\"[^\"]*\"|'[^']*')", "", h)
    if len(h) > limite:   # artigo muito longo: tira os estilos inline para caber
        h = re.sub(r"(?i)\sstyle\s*=\s*(\"[^\"]*\"|'[^']*')", "", h)
    return h if len(h) <= limite else ""
