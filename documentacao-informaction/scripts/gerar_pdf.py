#!/usr/bin/env python3
"""Gera o PDF A4 de um modelo HTML de documentação, com rodapé "texto • Página X de Y".

Uso: python3 gerar_pdf.py documento.html [saida.pdf]
O texto da esquerda do rodapé vem de <meta name="rodape" content="..."> no HTML;
<meta name="rodape-fonte" content="mono"> deixa o rodapé em fonte mono (modelo de API).
Requer: pip install playwright && python3 -m playwright install chromium
(ou um Chrome instalado: o script tenta usar /usr/bin/google-chrome).
"""
import html, os, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

entrada = Path(sys.argv[1]).resolve()
saida = Path(sys.argv[2]) if len(sys.argv) > 2 else entrada.with_suffix(".pdf")
texto = entrada.read_text(encoding="utf-8")
m = re.search(r'<meta\s+name="rodape"\s+content="([^"]*)"', texto)
rodape = html.escape(html.unescape(m.group(1))) if m else ""
mono = re.search(r'<meta\s+name="rodape-fonte"\s+content="mono"', texto) is not None
fonte = "'Liberation Mono', 'Courier New', monospace" if mono else "Arial, Helvetica, sans-serif"

rod = (f'<div style="width:100%;font-family:{fonte};font-size:8px;color:#71717a;'
       'padding:0 15mm;display:flex;justify-content:space-between">'
       f'<span>{rodape}</span><span>Página <span class="pageNumber"></span> de '
       '<span class="totalPages"></span></span></div>')

with sync_playwright() as p:
    exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
    nav = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    pg = nav.new_page()
    pg.goto(entrada.as_uri())
    pg.pdf(path=str(saida), format="A4", print_background=True, display_header_footer=True,
           header_template="<span></span>", footer_template=rod,
           margin={"top": "14mm", "bottom": "18mm", "left": "15mm", "right": "15mm"})
    nav.close()
print(saida)
