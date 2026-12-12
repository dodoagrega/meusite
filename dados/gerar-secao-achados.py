#!/usr/bin/env python3
"""Gera a secao "Achados com link" (afiliados) na pagina do site.

Estrategia aprovada por Douglas (12/12/2026): produto provado no video,
preco que ele viu com data, veredito "ta no preco?" e botao de afiliado
quando houver link. Feedback dele no mesmo dia: preco discreto demais,
falta gatilho para clicar na imagem; capa melhor mesclando a capa do
video (rosto dele, estilo campeao: texto grande amarelo/vermelho, uma
ideia, amarelo/verde) com a foto do produto que ele mandou. Feedback
seguinte dele: secao so com produtos mais baratos online (sem card
"nao ta no preco") e verde no lugar do vermelho dominante
(faixa/botao/destaques verdes, placa de preco amarela). Cada card ganha capa
propria: rosto da capa do Reel + produto recortado do print dele (so o
produto, sem preco/ganhos da tela do app -- REGRA: nunca mostrar os
ganhos dele), preco online em placa grande com seta, imagem clicavel
para o mesmo link do botao e preco em destaque no HTML. Sem clickbait:
preco real visto em 12/12/2026, pode mudar; preco do video e registro
com data, nunca prometer que o preco do link e o mesmo; aviso
#publi/afiliado visivel (CONAR); sem link inventado. Bloco entre marcadores
ACHADOS:INICIO/FIM, fora dos blocos que gerar-index-shorts.py reescreve:
sobrevive a regeneracao diaria. Imagens locais embutidas como data URI
(sem hotlink de CDN); capas geradas salvas em captacao/achados/.
Rodar: python3 gerar-secao-achados.py [--site caminho]
"""
import argparse, base64, html, io, re, sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:
    print("ERRO: Pillow nao instalado (pip install pillow)")
    sys.exit(1)

BASE = Path(__file__).resolve().parent
SITE = BASE.parent / "index-shorts.html"
ROSTO = BASE.parent / "captacao" / "reel-cortador" / "capa-base.jpg"
CAPAS_DIR = BASE.parent / "captacao" / "achados"
USER_FILES = BASE.parents[2] / "user" / "files"
FONTE = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"
LARGURA, ALTURA, QUALIDADE = 560, 747, 72  # 3:4, corte da grade

# Fonte da verdade (12/12/2026): missao cortador. Links de afiliado
# gerados pelo proprio Douglas no Mercado Livre. "recorte" = caixa do
# produto dentro do print que ele mandou (sem preco/ganhos da tela).
ACHADOS = [
    {"slug": "cortador", "nome": "Cortador de unha Unhex",
     "titulo": [("SUMIU MEU", "#ffe600"), ("CORTADOR?", "#2ee06f")],
     "preco": "R$ 23,90", "preco_sub": "conjunto mãos + pés",
     "print": "4AC85740-C137-4D03-B7A4-F331FCC91594-photo-42298BEE-9EDD-49F2-B583-A7F55B792E2A.jpg",
     "recorte": (8, 28, 592, 572),
     "visto": "Na drogaria paguei R$ 15,90 em um (12/12/2026). Levei dois.",
     "veredito": "Tá no preço", "ok": True,
     "online": "Online: conjunto Unhex For Men, mãos + pés, R$ 23,90 no Mercado Livre (visto em 12/12/2026; o preço pode mudar).",
     "url": "https://meli.la/22ZLQy3", "botao": "Compre sem sair de casa #publi"},
    {"slug": "alicate", "nome": "Alicate de cutícula",
     "titulo": [("ALICATE", "#ffe600"), ("MUNDIAL 522", "#2ee06f")],
     "preco": "R$ 21,90", "preco_sub": "no mercado: R$ 35,59",
     "print": "14B7C3A0-4320-40AB-886C-144603E8C2BB-photo-4F57933E-EEDF-41CE-AA78-D5111DC642F8.jpg",
     "recorte": (345, 0, 838, 1012),
     "visto": "No supermercado estava R$ 35,59 (12/12/2026).",
     "veredito": "Tá no preço", "ok": True,
     "online": "Online: Alicate para Cutículas Mundial 522 Classic Profissional, R$ 21,90 no Mercado Livre (visto em 12/12/2026; o preço pode mudar).",
     "url": "https://meli.la/2ZSY3KW", "botao": "Compre sem sair de casa #publi"},
]

CSS = """/* Achados com link: cards de afiliado */
.achados-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(220px,1fr)); gap:16px; margin-top:16px; }
.achado-card { display:flex; flex-direction:column; gap:6px; }
.achado-img { position:relative; display:block; aspect-ratio:3/4; overflow:hidden; border-radius:12px; background:#111; }
.achado-img img { width:100%; height:100%; object-fit:cover; display:block; }
a.achado-img { cursor:pointer; }
a.achado-img:hover img, a.achado-img:focus img { transform:scale(1.04); }
.achado-img img { transition:transform .2s ease; }
.achado-veredito { position:absolute; top:8px; left:8px; color:#fff; font-size:12px; font-weight:700; padding:4px 9px; border-radius:20px; }
.achado-veredito.ok { background:#0a7d2c; }
.achado-nome { font-weight:900; font-size:17px; margin-top:4px; }
.achado-preco { font-weight:900; font-size:34px; line-height:1.05; color:#2ee06f; }
.achado-preco small { display:block; font-size:13px; font-weight:700; opacity:.8; color:inherit; }
.achado-txt { font-size:14px; line-height:1.4; opacity:.85; }
.achado-chamada { display:block; text-align:center; font-weight:900; font-size:19px; letter-spacing:.02em; padding:9px 10px; border-radius:12px; background:#0a7d2c; color:#fff; margin-top:6px; }
.achado-btn { display:inline-block; text-align:center; font-weight:900; font-size:16px; padding:12px 14px; border-radius:20px; background:#0a7d2c; color:#fff; text-decoration:none; margin-top:4px; }
.achado-btn.off { background:transparent; border:1px solid currentColor; color:inherit; opacity:.6; pointer-events:none; }
.achados-aviso { font-size:13px; opacity:.75; margin-top:12px; }"""


def fonte(tamanho):
    return ImageFont.truetype(FONTE, tamanho)


def texto_ajustado(draw, texto, largura_max, tamanho):
    while tamanho > 20 and draw.textlength(texto, font=fonte(tamanho)) > largura_max:
        tamanho -= 4
    return fonte(tamanho)


def capa(a):
    """Capa do card: rosto da capa do video + produto + placa de preco."""
    W, H = LARGURA, ALTURA
    rosto = Image.open(ROSTO).convert("RGB")
    # Fundo: rosto ampliado e escurecido (clima da capa do Reel).
    fundo = rosto.resize((W, int(W * rosto.height / rosto.width)))
    fundo = fundo.crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(6))
    fundo = Image.blend(fundo, Image.new("RGB", (W, H), (10, 10, 10)), 0.45)
    im = fundo
    draw = ImageDraw.Draw(im, "RGBA")

    # Titulo campeao: uma ideia, amarelo/vermelho, contorno preto.
    y = 18
    for linha, cor in a["titulo"]:
        f = texto_ajustado(draw, linha, W - 36, 74)
        draw.text((W // 2, y), linha, font=f, fill=cor, anchor="ma",
                  stroke_width=7, stroke_fill=(0, 0, 0))
        y += int(f.size * 1.08)

    # Rosto dele a esquerda, produto a direita (mescla capa + produto).
    rosto_card = rosto.crop((0, 120, rosto.width, 1250)).resize((300, 314))
    mascara = Image.new("L", rosto_card.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle(
        [0, 0, rosto_card.width, rosto_card.height], 28, fill=255)
    im.paste(rosto_card, (14, y + 8), mascara)
    draw.rounded_rectangle([14, y + 8, 314, y + 322], 28,
                           outline=(255, 230, 0), width=5)

    if a["print"]:
        prod = Image.open(USER_FILES / a["print"]).convert("RGB")
        prod = prod.crop(a["recorte"])
        prod.thumbnail((238, 330))
        px, py = W - prod.width - 14, y + 330 - prod.height
        sombra = Image.new("RGBA", (prod.width + 16, prod.height + 16), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle(
            [8, 8, prod.width + 8, prod.height + 8], 22, fill=(0, 0, 0, 170))
        im.paste(sombra, (px - 8, py - 2), sombra)
        m = Image.new("L", prod.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, prod.width, prod.height], 20, fill=255)
        im.paste(prod, (px, py), m)
        draw.rounded_rectangle([px, py, px + prod.width, py + prod.height], 20,
                               outline=(255, 255, 255), width=5)
        # Seta verde apontando a prova (o produto), por cima das bordas.
        draw.polygon([(286, y + 262), (px + 34, y + 262), (px + 34, y + 236),
                      (px + 84, y + 282), (px + 34, y + 328), (px + 34, y + 302),
                      (286, y + 302)], fill=(10, 180, 70),
                     outline=(0, 0, 0), width=4)

    # Chamada de compra (feedback 12/12/2026): so cards com link.
    if a["url"]:
        draw.rounded_rectangle([22, H - 240, W - 22, H - 188], 18,
                               fill=(10, 125, 44), outline=(0, 0, 0), width=5)
        f_ch = texto_ajustado(draw, "COMPRE SEM SAIR DE CASA", W - 70, 36)
        draw.text((W // 2, H - 236), "COMPRE SEM SAIR DE CASA", font=f_ch,
                  fill=(255, 255, 255), anchor="ma")

    # Placa de preco grande embaixo (o gatilho do clique).
    placa_y = H - 178
    cor_placa = (255, 230, 0)
    cor_texto = (17, 17, 17)
    draw.rounded_rectangle([22, placa_y, W - 22, H - 22], 30,
                           fill=cor_placa, outline=(0, 0, 0), width=6)
    f_preco = texto_ajustado(draw, a["preco"], W - 90, 88)
    draw.text((W // 2, placa_y + 8), a["preco"], font=f_preco,
              fill=cor_texto, anchor="ma")
    draw.text((W // 2, H - 58), a["preco_sub"], font=fonte(29),
              fill=cor_texto, anchor="ma")

    CAPAS_DIR.mkdir(parents=True, exist_ok=True)
    im.save(CAPAS_DIR / f"capa-achado-{a['slug']}.jpg", "JPEG", quality=88)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=QUALIDADE, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def card(a):
    nome = html.escape(a["nome"])
    veredito = html.escape(a["veredito"])
    cls = "ok" if a["ok"] else "nao"
    img = capa(a)
    alt = html.escape(f"{a['nome']} por {a['preco']} — capa da missão cortador de unha")
    miolo = (f'<img src="{img}" alt="{alt}" loading="lazy" width="{LARGURA}" '
             f'height="{ALTURA}"><span class="achado-veredito {cls}">{veredito}</span>')
    if a["url"]:
        imagem = (f'<a class="achado-img" href="{a["url"]}" target="_blank" '
                  f'rel="noopener sponsored" aria-label="Ver {nome} no Mercado Livre #publi">{miolo}</a>')
        chamada = '<span class="achado-chamada">COMPRE SEM SAIR DE CASA</span>'
        botao = (f'<a class="achado-btn" href="{a["url"]}" target="_blank" '
                 f'rel="noopener sponsored">{html.escape(a["botao"])}</a>')
    else:
        chamada = ""
        imagem = f'<span class="achado-img">{miolo}</span>'
        botao = (f'<span class="achado-btn off" aria-disabled="true">'
                 f'{html.escape(a["botao"])}</span>') if a["botao"] else ""
    sub = "online, visto em 12/12/2026 — pode mudar" if a["url"] else "no supermercado, 12/12/2026"
    return f"""      <article class="achado-card">
        {imagem}
        <span class="achado-nome">{nome}</span>
        <span class="achado-preco">{html.escape(a["preco"])}<small>{sub}</small></span>
        <span class="achado-txt">{html.escape(a["visto"])}</span>
        <span class="achado-txt">{html.escape(a["online"])}</span>
        {chamada}
        {botao}
      </article>"""


def bloco():
    cards = "\n".join(card(a) for a in ACHADOS)
    return f"""<!-- ACHADOS:INICIO (gerado por gerar-secao-achados.py, nao editar a mao) -->
<section id="achados" class="section">
  <div class="section-title">🛒 ACHADOS COM LINK — TÁ NO PREÇO?</div>
  <p class="section-note">Produto que eu provei na missão, com o preço que eu vi e a data. Para quem não quer ir ao mercado, deixo o link online. #publi</p>
  <div class="achados-grid">
{cards}
  </div>
  <p class="achados-aviso">#publi — as imagens e os botões são links de afiliado: se você comprar por eles, eu posso ganhar uma comissão, sem custo extra para você. O preço do vídeo é registro da data indicada; o preço online pode mudar a qualquer momento, confira no anúncio antes de comprar.</p>
</section>
<!-- ACHADOS:FIM -->"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", default=None, help="caminho da pagina")
    opts = parser.parse_args()
    site = Path(opts.site) if opts.site else SITE
    page = site.read_text(encoding="utf-8")
    if ".achados-grid" in page:
        # Atualiza o CSS da secao (feedback do preco discreto, 12/12/2026).
        page, n = re.subn(r"/\* Achados com link: cards de afiliado \*/.*?\.achados-aviso \{[^}]*\}",
                          lambda m: CSS, page, count=1, flags=re.S)
        if not n:
            print("ERRO: CSS da secao nao encontrado para atualizar")
            return 1
    else:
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
