#!/usr/bin/env python3
"""Gera a secao "Achados com link" (afiliados) na pagina do site.

Estrategia aprovada por Douglas (12/12/2026): produto provado no video,
preco que ele viu com data, veredito "ta no preco?" e botao de afiliado
quando houver link. Regras: preco do video e registro com data, nunca
prometer que o preco do link e o mesmo; aviso #publi/afiliado visivel
(CONAR); sem link inventado (card sem link fica "link em breve" ou sem
botao). Bloco entre marcadores ACHADOS:INICIO/FIM, fora dos blocos que
gerar-index-shorts.py reescreve: sobrevive a regeneracao diaria.
Imagem local embutida como data URI (sem hotlink de CDN).
Rodar: python3 gerar-secao-achados.py [--site caminho]
"""
import argparse, base64, html, io, re, sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("ERRO: Pillow nao instalado (pip install pillow)")
    sys.exit(1)

BASE = Path(__file__).resolve().parent
SITE = BASE.parent / "index-shorts.html"
CAPA = BASE.parent / "captacao" / "reel-cortador" / "capa-reel-cortador-v4.jpg"
LARGURA, QUALIDADE = 420, 65

# Fonte da verdade (12/12/2026): missao cortador. Link de afiliado do
# cortador gerado pelo proprio Douglas no Mercado Livre.
ACHADOS = [
    {"nome": "Cortador de unha Unhex",
     "visto": "Na drogaria paguei R$ 15,90 em um (12/12/2026). Levei dois.",
     "veredito": "Tá no preço", "ok": True,
     "online": "Online: conjunto Unhex For Men, mãos + pés, R$ 23,90 no Mercado Livre (visto em 12/12/2026; o preço pode mudar).",
     "url": "https://meli.la/22ZLQy3", "botao": "Ver no Mercado Livre #publi"},
    {"nome": "Alicate de cutícula",
     "visto": "No supermercado estava R$ 35,59 (12/12/2026).",
     "veredito": "Tá no preço", "ok": True,
     "online": "Online: Alicate para Cutículas Mundial 522 Classic Profissional, R$ 21,90 no Mercado Livre (visto em 12/12/2026; o preço pode mudar).",
     "url": "https://meli.la/2ZSY3KW", "botao": "Ver no Mercado Livre #publi"},
    {"nome": "Pinça",
     "visto": "No supermercado estava R$ 47,99 (12/12/2026). Um espanto.",
     "veredito": "Não tá no preço", "ok": False,
     "online": "Sem link: o veredito é honesto mesmo sem botão de compra.",
     "url": None, "botao": None},
]

CSS = """/* Achados com link: cards de afiliado */
.achados-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(220px,1fr)); gap:16px; margin-top:16px; }
.achado-card { display:flex; flex-direction:column; gap:6px; }
.achado-img { position:relative; display:block; aspect-ratio:3/4; overflow:hidden; border-radius:12px; background:#111; }
.achado-img img { width:100%; height:100%; object-fit:cover; display:block; }
.achado-veredito { position:absolute; top:8px; left:8px; color:#fff; font-size:11px; font-weight:700; padding:3px 7px; border-radius:20px; }
.achado-veredito.ok { background:#0a7d2c; }
.achado-veredito.nao { background:#c00; }
.achado-nome { font-weight:900; font-size:16px; margin-top:4px; }
.achado-txt { font-size:14px; line-height:1.4; opacity:.85; }
.achado-btn { display:inline-block; text-align:center; font-weight:900; padding:10px 14px; border-radius:20px; background:#ffe600; color:#111; text-decoration:none; margin-top:4px; }
.achado-btn.off { background:transparent; border:1px solid currentColor; color:inherit; opacity:.6; pointer-events:none; }
.achados-aviso { font-size:13px; opacity:.75; margin-top:12px; }"""


def img_data_uri():
    im = Image.open(CAPA).convert("RGB")
    im = im.resize((LARGURA, int(LARGURA * 4 / 3)))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=QUALIDADE, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def card(a, img):
    nome = html.escape(a["nome"])
    veredito = html.escape(a["veredito"])
    cls = "ok" if a["ok"] else "nao"
    if a["url"]:
        botao = (f'<a class="achado-btn" href="{a["url"]}" target="_blank" '
                 f'rel="noopener sponsored">{html.escape(a["botao"])}</a>')
    elif a["botao"]:
        botao = f'<span class="achado-btn off" aria-disabled="true">{html.escape(a["botao"])}</span>'
    else:
        botao = ""
    return f"""      <article class="achado-card">
        <span class="achado-img"><img src="{img}" alt="Missão cortador de unha: {nome}" loading="lazy" width="420" height="560"><span class="achado-veredito {cls}">{veredito}</span></span>
        <span class="achado-nome">{nome}</span>
        <span class="achado-txt">{html.escape(a["visto"])}</span>
        <span class="achado-txt">{html.escape(a["online"])}</span>
        {botao}
      </article>"""


def bloco():
    img = img_data_uri()
    cards = "\n".join(card(a, img) for a in ACHADOS)
    return f"""<!-- ACHADOS:INICIO (gerado por gerar-secao-achados.py, nao editar a mao) -->
<section id="achados" class="section">
  <div class="section-title">🛒 ACHADOS COM LINK — TÁ NO PREÇO?</div>
  <p class="section-note">Produto que eu provei na missão, com o preço que eu vi e a data. Para quem não quer ir ao mercado, deixo o link online. #publi</p>
  <div class="achados-grid">
{cards}
  </div>
  <p class="achados-aviso">#publi — os botões são links de afiliado: se você comprar por eles, eu posso ganhar uma comissão, sem custo extra para você. O preço do vídeo é registro da data indicada; o preço online pode mudar a qualquer momento, confira no anúncio antes de comprar.</p>
</section>
<!-- ACHADOS:FIM -->"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", default=None, help="caminho da pagina")
    opts = parser.parse_args()
    site = Path(opts.site) if opts.site else SITE
    page = site.read_text(encoding="utf-8")
    if ".achados-grid" not in page:
        anchor = ".section-note { opacity:.75; margin-top:4px; }"
        if anchor not in page:
            print("ERRO: ancora de CSS nao encontrada")
            return 1
        page = page.replace(anchor, anchor + "\n" + CSS, 1)
    novo = bloco()
    if "<!-- ACHADOS:INICIO" in page:
        page, n = re.subn(r"<!-- ACHADOS:INICIO.*?<!-- ACHADOS:FIM -->",
                          lambda m: novo, page, count=1, flags=re.S)
    else:
        # Antes do CTA final, depois dos videos longos.
        page, n = re.subn(r'(<section class="section">\s*<div class="cta">)',
                          lambda m: novo + "\n" + m.group(1), page, count=1)
    if not n:
        print("ERRO: ponto de insercao nao encontrado")
        return 1
    if 'href="#achados"' not in page:
        page = page.replace('<a href="#longos">VÍDEOS LONGOS</a>',
                            '<a href="#longos">VÍDEOS LONGOS</a>\n      <a href="#achados">ACHADOS</a>', 1)
    site.write_text(page, encoding="utf-8")
    print(f"secao Achados com {len(ACHADOS)} cards escrita em {site} "
          f"({site.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
