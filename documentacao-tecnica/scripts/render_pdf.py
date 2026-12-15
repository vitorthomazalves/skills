"""Converte um documento HTML (feito a partir dos templates) em PDF A4.

Uso:
    python render_pdf.py entrada.html saida.pdf

O rodapé "<texto> | Página X de Y" é gerado pelo Chrome em todas as páginas,
a partir do primeiro <span> da div .footer do HTML (que é removida do corpo).
Requer: pip install playwright && python -m playwright install chromium
"""
import html
import pathlib
import sys

from playwright.sync_api import sync_playwright

FONT = "font-family: Inter, Arial, Helvetica, sans-serif; font-size: 7pt; color: #5b6270;"


def main(src: str, dst: str) -> None:
    src_path = pathlib.Path(src).resolve()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(src_path.as_uri())
        page.wait_for_load_state("networkidle")
        left = page.evaluate(
            """() => {
                const f = document.querySelector('.footer');
                const t = f ? f.querySelector('span').textContent : '';
                if (f) f.remove();
                const pg = document.querySelector('.page');
                if (pg) pg.style.minHeight = 'auto';
                return t;
            }"""
        )
        footer = (
            f'<div style="width:100%; margin:0 18mm; padding-top:5px; border-top:1px solid #e2e4e9; '
            f'display:flex; justify-content:space-between; {FONT}">'
            f"<span>{html.escape(left)}</span>"
            '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>'
        )
        page.pdf(
            path=dst,
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template=footer,
            margin={"top": "16mm", "bottom": "20mm", "left": "18mm", "right": "18mm"},
        )
        browser.close()
    print(f"PDF gerado: {dst}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
