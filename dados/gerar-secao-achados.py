#!/usr/bin/env python3
"""Gera a secao "Achados com link" (afiliados) na pagina do site.

Estrategia aprovada por Douglas (12/12/2026): produto provado no video,
preco que ele viu com data, veredito "ta no preco?" e botao de afiliado
quando houver link. Feedback dele no mesmo dia: preco discreto demais,
falta gatilho para clicar na imagem; capa mesclando a capa do video
com a foto do produto que ele mandou. Feedback dele as 22h56 do
mesmo dia: trocar a imagem dele (rosto grande) por frame do video que
mostra a etiqueta do produto, titulo "Dodoagrega achou uma opcao
melhor" (estilo campeao: texto grande amarelo/verde, uma ideia). Feedback
seguinte dele: secao so com produtos mais baratos online (sem card
"nao ta no preco") e verde no lugar do vermelho dominante.
Feedback 23h01 do mesmo dia: tag sobre a imagem da etiqueta
("NA DROGARIA"/"NO SUPERMERCADO") e tag do produto online.
Correcao 23h05 dele: posicao errada -- selos pequenos sobrepostos
no canto de cada imagem, tag do local perto da area da etiqueta e
"MERCADO LIVRE" (de onde e) sobre a foto do produto, sem tampar
o preco da etiqueta nem o produto. Feedback 13/12/2026 dele: etiqueta
animada em SVG unico (camadas em <g>, texto editavel em <text>, sem
imagem externa) em faixa propria acima da capa, mostrando a vantagem
de comprar online (loja x Mercado Livre, quanto sai a menos), sem
sobrepor titulo/etiqueta/produto/placa de preco. 13/12/2026 a tarde:
kit Herbissimo confirmado no navegador (link certo gerado por ele,
preco total do kit e valor por pote na etiqueta, foto do pote do
video sem placas vizinhas, prova no leitor da drogaria). Feedback
13/12/2026 a tarde: na miniatura nao ficava claro o preco da unidade
dos dois lados; placa da capa virou comparativa dividida, unidade
grande na loja e no Mercado Livre, detalhe do kit/conjunto menor.
Feedback seguinte dele: trocar as fotos do Herbissimo -- um pote so
na prateleira da drogaria (nao a tela do leitor) e o kit com 12 do
Mercado Livre (composicao honesta 3x4 do pote do video, selo KIT 12),
para a miniatura mostrar a quantidade dos dois lados. Feedback seguinte
dele: a ordem estava errada -- Achados sempre do mais recente para o
mais antigo (Herbissimo 13/12 primeiro; entre os de 12/12, ordem
relativa atual preservada). Feedback 14/12/2026 dele: o cortador
ganhou segunda opcao de compra do mesmo produto na Shopee
(R$ 25,99, frete gratis com cupom, link gerado por ele); card com
duas opcoes mostra um botao por marketplace, preco claro nos dois,
sem mudar capa/etiqueta nem a ordem dos cards.
(faixa/botao/destaques verdes, placa de preco amarela). Cada card ganha capa
propria: frame da etiqueta no video (captacao/achados/frame-etiqueta-*)
+ produto recortado do print dele (so o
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
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:
    print("ERRO: Pillow nao instalado (pip install pillow)")
    sys.exit(1)

BASE = Path(__file__).resolve().parent
SITE = BASE.parent / "index-shorts.html"
CAPAS_DIR = BASE.parent / "captacao" / "achados"
USER_FILES = BASE.parents[2] / "user" / "files"
FONTE = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"
LARGURA, ALTURA, QUALIDADE = 560, 747, 72  # 3:4, corte da grade

# Fonte da verdade (12/12/2026): missao cortador. Links de afiliado
# gerados pelo proprio Douglas no Mercado Livre. "recorte" = caixa do
# produto dentro do print que ele mandou (sem preco/ganhos da tela).
ACHADOS = [
    {"slug": "cortador", "nome": "Cortador de unha Unhex",
     "titulo": [("DODOAGREGA", "#ffe600"), ("ACHOU UMA", "#2ee06f"),
                ("OPÇÃO MELHOR", "#ffe600")],
     "frame": "frame-etiqueta-cortador.jpg", "frame_recorte": (110, 0, 720, 610),
     "tag_local": "NA DROGARIA",
     "preco": "R$ 23,90", "preco_sub": "conjunto mãos + pés",
     "capa_loja": ("NA DROGARIA", "R$ 15,90", "cada um"),
     "capa_online": ("MERCADO LIVRE", "R$ 23,90", "conjunto mãos + pés"),
     "print": "4AC85740-C137-4D03-B7A4-F331FCC91594-photo-42298BEE-9EDD-49F2-B583-A7F55B792E2A.jpg",
     "recorte": (8, 28, 592, 572), "data": "12/12/2026",
     "visto": "Na drogaria paguei R$ 15,90 em um (12/12/2026). Levei dois.",
     "veredito": "Tá no preço", "ok": True,
     "online": "Online, duas opções do mesmo conjunto mãos + pés: R$ 23,90 no Mercado Livre (visto em 12/12/2026) ou R$ 25,99 na Shopee, frete grátis com cupom (visto em 14/12/2026). O preço pode mudar; escolha onde você já tem conta.",
     "etiqueta": ("2 NA DROGARIA", "R$ 31,80", "KIT MERCADO LIVRE", "R$ 7,90 A MENOS"),
     "url": "https://meli.la/22ZLQy3", "botao": "Compre sem sair de casa #publi",
     "opcoes": [
         {"marketplace": "Mercado Livre", "preco": "R$ 23,90",
          "url": "https://meli.la/22ZLQy3"},
         {"marketplace": "Shopee", "preco": "R$ 25,99",
          "url": "https://s.shopee.com.br/115GCHWUQk"},
     ]},
    {"slug": "alicate", "nome": "Alicate de cutícula",
     "titulo": [("DODOAGREGA", "#ffe600"), ("ACHOU UMA", "#2ee06f"),
                ("OPÇÃO MELHOR", "#ffe600")],
     "frame": "frame-etiqueta-alicate.jpg", "frame_recorte": (50, 400, 710, 1060),
     "tag_local": "NO SUPERMERCADO",
     "preco": "R$ 21,90", "preco_sub": "no mercado: R$ 35,59",
     "capa_loja": ("NO SUPERMERCADO", "R$ 35,59", "cada um"),
     "capa_online": ("MERCADO LIVRE", "R$ 21,90", "cada um"),
     "print": "14B7C3A0-4320-40AB-886C-144603E8C2BB-photo-4F57933E-EEDF-41CE-AA78-D5111DC642F8.jpg",
     "recorte": (345, 0, 838, 1012), "data": "12/12/2026",
     "visto": "No supermercado estava R$ 35,59 (12/12/2026).",
     "veredito": "Tá no preço", "ok": True,
     "online": "Online: Alicate para Cutículas Mundial 522 Classic Profissional, R$ 21,90 no Mercado Livre (visto em 12/12/2026; o preço pode mudar).",
     "etiqueta": ("NO SUPERMERCADO", "R$ 35,59", "MERCADO LIVRE", "R$ 13,69 A MENOS"),
     "url": "https://meli.la/2ZSY3KW", "botao": "Compre sem sair de casa #publi"},
    {"slug": "herbissimo", "nome": "Herbíssimo Tradicional — kit com 12",
     "titulo": [("DODOAGREGA", "#ffe600"), ("ACHOU UMA", "#2ee06f"),
                ("OPÇÃO MELHOR", "#ffe600")],
     "frame": "frame-pote-herbissimo.jpg", "frame_recorte": (170, 320, 660, 820),
     "tag_local": "NA DROGARIA",
     "prova": "um pote na prateleira da drogaria, preço provado no leitor do vídeo",
     "prova_curta": "a prateleira", "produto_desc": "kit com 12 potes",
     "preco": "R$ 67,26", "preco_sub": "kit 12 · R$ 5,61 por pote",
     "capa_loja": ("NA DROGARIA", "R$ 8,99", "por pote"),
     "capa_online": ("MERCADO LIVRE", "R$ 5,61", "por pote · kit R$ 67,26"),
     "print": None, "produto": "produto-herbissimo.jpg", "kit_qtd": 12,
     "recorte": (20, 30, 760, 680), "data": "13/12/2026",
     "visto": "Na drogaria paguei R$ 8,99 em um pote (13/12/2026). Levei dois: R$ 17,98.",
     "veredito": "Tá no preço", "ok": True,
     "online": "Online: Kit 12 Herbíssimo Tradicional Pote 55g, R$ 67,26 no Mercado Livre, frete grátis (visto em 13/12/2026; o preço pode mudar). Sai R$ 5,61 por pote. O link abre meu perfil com o kit em destaque; toque em Ir para produto.",
     "etiqueta": ("NA DROGARIA", "R$ 8,99/POTE", "KIT 12 · R$ 67,26",
                  "R$ 3,38 A MENOS POR POTE", "R$ 5,61/POTE"),
     "url": "https://meli.la/2jTTf7S", "botao": "Compre sem sair de casa #publi"},
]

CSS = """/* Achados com link: cards de afiliado */
.achados-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(220px,1fr)); gap:16px; margin-top:16px; }
.achado-card { display:flex; flex-direction:column; gap:6px; }
.achado-img { position:relative; display:block; aspect-ratio:3/4; overflow:hidden; border-radius:12px; background:#111; }
.achado-img img { width:100%; height:100%; object-fit:cover; display:block; }
a.achado-img { cursor:pointer; }
a.achado-img:hover img, a.achado-img:focus img { transform:scale(1.04); }
.achado-img img { transition:transform .2s ease; }
.achado-nome { font-weight:900; font-size:17px; margin-top:4px; }
.achado-preco { font-weight:900; font-size:34px; line-height:1.05; color:#2ee06f; }
.achado-preco small { display:block; font-size:13px; font-weight:700; opacity:.8; color:inherit; }
.achado-txt { font-size:14px; line-height:1.4; opacity:.85; }
.achado-btn { display:inline-block; text-align:center; font-weight:900; font-size:16px; padding:12px 14px; border-radius:20px; background:#0a7d2c; color:#fff; text-decoration:none; margin-top:4px; }
.achado-btn.off { background:transparent; border:1px solid currentColor; color:inherit; opacity:.6; pointer-events:none; }
.achado-opcoes { display:grid; gap:8px; margin-top:4px; }
.achado-opcoes .achado-btn { margin-top:0; line-height:1.3; }
.achado-etiqueta { display:block; width:100%; height:auto; }
.achado-etiqueta .etq-loja { animation:etq-destaque-loja 4s ease-in-out infinite; }
.achado-etiqueta .etq-online { transform-origin:515px 95px; animation:etq-destaque-online 4s ease-in-out infinite; }
.achado-etiqueta .etq-seta { animation:etq-desliza 4s ease-in-out infinite; }
@keyframes etq-destaque-loja { 0%,42% { opacity:1; } 55%,92% { opacity:.55; } 100% { opacity:1; } }
@keyframes etq-destaque-online { 0%,42% { opacity:.65; transform:scale(1); } 55%,92% { opacity:1; transform:scale(1.03); } 100% { opacity:.65; transform:scale(1); } }
@keyframes etq-desliza { 0%,42% { transform:translateX(0); } 55%,92% { transform:translateX(10px); } 100% { transform:translateX(0); } }
@media (prefers-reduced-motion: reduce) { .achado-etiqueta .etq-loja, .achado-etiqueta .etq-online, .achado-etiqueta .etq-seta { animation:none; opacity:1; } }
.achados-aviso { font-size:13px; opacity:.75; margin-top:12px; }"""


def fonte(tamanho):
    return ImageFont.truetype(FONTE, tamanho)


def texto_ajustado(draw, texto, largura_max, tamanho):
    while tamanho > 12 and draw.textlength(texto, font=fonte(tamanho)) > largura_max:
        tamanho -= 2
    return fonte(tamanho)


def tag(draw, x, y, texto, fundo, cor_texto, ancora="esquerda"):
    """Selo pequeno sobreposto no canto da imagem (feedback 23h05)."""
    f = fonte(21)
    largura = int(draw.textlength(texto, font=f)) + 28
    if ancora == "direita":
        x -= largura
    draw.rounded_rectangle([x, y, x + largura, y + 36], 18,
                           fill=fundo, outline=(0, 0, 0), width=4)
    draw.text((x + largura // 2, y + 6), texto, font=f,
              fill=cor_texto, anchor="ma")


def composicao_kit(pote, qtd):
    """Kit honesto: grade 3x4 do pote do video + selo KIT 12.

    Feedback 13/12/2026: um potinho so no lado do Mercado Livre nao
    mostrava que o anuncio e kit com 12. Sem foto do anuncio acessivel,
    repete o pote real do video em grade, com faixa livre no topo
    (tag MERCADO LIVRE) e selo KIT 12 embaixo, sem cobrir pote nenhum.
    """
    cols = 3
    rows = (qtd + cols - 1) // cols
    cell_w, cell_h, faixa = 240, 210, 120
    kit = Image.new("RGB", (cols * cell_w, faixa + rows * cell_h + faixa),
                    (245, 245, 240))
    pote_cell = pote.resize((cell_w - 8, cell_h - 8))
    for i in range(qtd):
        x = (i % cols) * cell_w + 4
        y = faixa + (i // cols) * cell_h + 4
        kit.paste(pote_cell, (x, y))
    draw = ImageDraw.Draw(kit)
    texto_kit = f"KIT {qtd}"
    f = fonte(80)
    largura = int(draw.textlength(texto_kit, font=f)) + 64
    # Selo a direita: a seta verde da capa aponta da esquerda e nao
    # pode tampar o KIT 12 (conferencia visual 13/12/2026).
    x0 = kit.width - largura - 18
    y0 = kit.height - faixa + 12
    draw.rounded_rectangle([x0, y0, x0 + largura, y0 + faixa - 28], 40,
                           fill=(255, 230, 0), outline=(0, 0, 0), width=6)
    draw.text((x0 + largura // 2, y0 + 8), texto_kit, font=f,
              fill=(17, 17, 17), anchor="ma")
    return kit


def capa(a):
    """Capa do card: frame da etiqueta + produto + placa de preco."""
    W, H = LARGURA, ALTURA
    frame = Image.open(CAPAS_DIR / a["frame"]).convert("RGB")
    # Fundo: frame da etiqueta ampliado e escurecido.
    fundo = frame.resize((W, int(W * frame.height / frame.width)))
    fundo = fundo.crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(6))
    fundo = Image.blend(fundo, Image.new("RGB", (W, H), (10, 10, 10)), 0.45)
    im = fundo
    draw = ImageDraw.Draw(im, "RGBA")

    # Titulo campeao: uma ideia, amarelo/verde, contorno preto.
    # Regressao 13/12/2026 (print do Douglas): "OPCAO MELHOR" ficava
    # sobreposto a borda superior do frame da etiqueta -- a cedilha e o
    # contorno descem alem do passo nominal das linhas. Titulo um pouco
    # mais compacto e imagens posicionadas pela caixa REAL do texto
    # (textbbox com contorno), com respiro visivel antes do frame.
    y = 6
    titulo_fim = y
    for linha, cor in a["titulo"]:
        f = texto_ajustado(draw, linha, W - 36, 50)
        caixa = draw.textbbox((W // 2, y), linha, font=f, anchor="ma",
                              stroke_width=7)
        draw.text((W // 2, y), linha, font=f, fill=cor, anchor="ma",
                  stroke_width=7, stroke_fill=(0, 0, 0))
        titulo_fim = max(titulo_fim, caixa[3])
        y += int(f.size * 1.04)

    # Respiro titulo -> imagens; base das imagens fixa logo acima da
    # faixa "COMPRE SEM SAIR DE CASA" (H - 240), sem sobrepor nada.
    img_y = int(titulo_fim) + 18
    img_h = (H - 245) - img_y

    # Frame da etiqueta a esquerda, produto a direita.
    frame_card = frame.crop(a["frame_recorte"]).resize((300, img_h))
    mascara = Image.new("L", frame_card.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle(
        [0, 0, frame_card.width, frame_card.height], 28, fill=255)
    im.paste(frame_card, (14, img_y), mascara)
    draw.rounded_rectangle([14, img_y, 314, img_y + img_h], 28,
                           outline=(255, 230, 0), width=5)

    if a.get("produto") or a["print"]:
        prod = Image.open(CAPAS_DIR / a["produto"]).convert("RGB") if a.get("produto") \
            else Image.open(USER_FILES / a["print"]).convert("RGB")
        prod = prod.crop(a["recorte"])
        if a.get("kit_qtd"):
            prod = composicao_kit(prod, a["kit_qtd"])
        prod.thumbnail((238, img_h))
        px, py = W - prod.width - 14, img_y + img_h - prod.height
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
        ay = img_y + img_h - 68
        draw.polygon([(286, ay), (px + 34, ay), (px + 34, ay - 26),
                      (px + 84, ay + 20), (px + 34, ay + 66), (px + 34, ay + 40),
                      (286, ay + 40)], fill=(10, 180, 70),
                     outline=(0, 0, 0), width=4)
        # Selos sobrepostos (feedback 23h05): local perto da etiqueta
        # (canto inferior esquerdo do frame, sem tampar o preco) e
        # de onde e o produto online, sobre a foto dele.
        tag(draw, 22, img_y + img_h - 46, a["tag_local"],
            (255, 230, 0), (17, 17, 17))
        tag(draw, W - 22, py + 8, "MERCADO LIVRE",
            (10, 125, 44), (255, 255, 255), ancora="direita")

    # Chamada de compra (feedback 12/12/2026): so cards com link.
    if a["url"]:
        draw.rounded_rectangle([22, H - 240, W - 22, H - 188], 18,
                               fill=(10, 125, 44), outline=(0, 0, 0), width=5)
        f_ch = texto_ajustado(draw, "COMPRE SEM SAIR DE CASA", W - 70, 36)
        draw.text((W // 2, H - 236), "COMPRE SEM SAIR DE CASA", font=f_ch,
                  fill=(255, 255, 255), anchor="ma")

    # Placa comparativa embaixo (o gatilho do clique).
    # Regressao 13/12/2026 (print do Douglas): o preco_sub encostava na
    # borda inferior da placa e cortava a leitura.
    # Regressao 13/12/2026 a tarde (capa do Herbissimo): na miniatura
    # nao ficava claro o preco da UNIDADE dos dois lados -- o da
    # drogaria so aparecia pequeno no leitor e o do Mercado Livre
    # miudo embaixo do total do kit. Placa dividida em duas caixas,
    # preco da unidade grande e com contraste forte dos dois lados
    # (loja a esquerda, online a direita, na mesma ordem das fotos),
    # detalhe do kit/conjunto menor embaixo do preco online.
    placa_y, placa_fim = H - 178, H - 22
    caixas = [
        (22, a["capa_loja"], (17, 17, 17), (255, 230, 0),
         (255, 255, 255), (255, 255, 255)),
        (286, a["capa_online"], (10, 125, 44), (255, 255, 255),
         (255, 230, 0), (255, 255, 255)),
    ]
    for x0, (rotulo, preco_un, detalhe), fundo_c, cor_rot, cor_preco, cor_det in caixas:
        x1 = x0 + 252
        draw.rounded_rectangle([x0, placa_y, x1, placa_fim], 26,
                               fill=fundo_c, outline=(0, 0, 0), width=6)
        cx = (x0 + x1) // 2
        f_rot = texto_ajustado(draw, rotulo, 228, 21)
        f_preco = texto_ajustado(draw, preco_un, 228, 54)
        f_det = texto_ajustado(draw, detalhe, 228, 22)
        linhas = [(rotulo, f_rot, cor_rot), (preco_un, f_preco, cor_preco),
                  (detalhe, f_det, cor_det)]
        caixas_txt = [draw.textbbox((0, 0), t, font=f, anchor="ma")
                      for t, f, _ in linhas]
        alturas = [c[3] - c[1] for c in caixas_txt]
        respiros = [2, 4]
        bloco_alt = sum(alturas) + sum(respiros)
        topo = placa_y + (placa_fim - placa_y - bloco_alt) // 2
        y_txt = topo
        for (texto_l, f_l, cor_l), caixa_l, alt_l in zip(linhas, caixas_txt, alturas):
            draw.text((cx, y_txt - caixa_l[1]), texto_l, font=f_l,
                      fill=cor_l, anchor="ma")
            y_txt += alt_l + (respiros.pop(0) if respiros else 0)

    CAPAS_DIR.mkdir(parents=True, exist_ok=True)
    im.save(CAPAS_DIR / f"capa-achado-{a['slug']}.jpg", "JPEG", quality=88)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=QUALIDADE, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def etiqueta_svg(a):
    """Etiqueta animada de vantagem (SVG inline, faixa propria).

    Feedback 13/12/2026: mostrar a vantagem de comprar online --
    preco da loja x preco online e quanto sai a menos. Camadas em
    <g> nomeadas, texto editavel em <text>, animacao no CSS da secao
    (.achado-etiqueta), zero referencia externa, sem ganhos dele.
    Valores honestos de 12/12/2026; preco online pode mudar (texto
    do card). Fica acima da capa, sem sobrepor nada dela.
    """
    etq = a["etiqueta"]
    loja_rotulo, loja_preco, online_rotulo, vantagem = (
        html.escape(v) for v in etq[:4])
    preco_online = html.escape(etq[4] if len(etq) > 4 else a["preco"])
    rotulo = html.escape(f"{etq[0].capitalize()} {etq[1]}. "
                         f"{etq[2].capitalize()} {etq[4] if len(etq) > 4 else a['preco']}, "
                         f"{etq[3].lower()}.")
    # Texto longo (valor por pote) encolhe para caber com margem.
    fs_loja = 50 if len(etq[1]) <= 9 else 34
    fs_online = 50 if len(preco_online) <= 9 else 34
    fs_rotulo_online = 22 if len(etq[2]) <= 17 else 19
    fs_vantagem = 23 if len(etq[3]) <= 16 else 16
    fonte_svg = "Arial, Helvetica, sans-serif"
    return f"""<svg class="achado-etiqueta" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 190" role="img" aria-label="{rotulo}">
          <g class="etq-loja">
            <rect x="8" y="18" width="292" height="154" rx="20" fill="#1c1c1c" stroke="#ffd400" stroke-width="5"/>
            <text x="154" y="66" text-anchor="middle" font-family="{fonte_svg}" font-size="24" font-weight="900" fill="#ffd400">{loja_rotulo}</text>
            <text x="154" y="128" text-anchor="middle" font-family="{fonte_svg}" font-size="{fs_loja}" font-weight="900" fill="#ffffff">{loja_preco}</text>
          </g>
          <g class="etq-seta">
            <path d="M312 82 h34 v-18 l34 31 -34 31 v-18 h-34 z" fill="#2ee06f" stroke="#000" stroke-width="4" stroke-linejoin="round"/>
          </g>
          <g class="etq-online">
            <rect x="392" y="18" width="280" height="154" rx="20" fill="#0a7d2c" stroke="#000" stroke-width="5"/>
            <text x="532" y="58" text-anchor="middle" font-family="{fonte_svg}" font-size="{fs_rotulo_online}" font-weight="900" fill="#ffffff">{online_rotulo}</text>
            <text x="532" y="118" text-anchor="middle" font-family="{fonte_svg}" font-size="{fs_online}" font-weight="900" fill="#ffe600">{preco_online}</text>
            <text x="532" y="154" text-anchor="middle" font-family="{fonte_svg}" font-size="{fs_vantagem}" font-weight="900" fill="#ffffff">{vantagem}</text>
          </g>
        </svg>"""


def card(a):
    nome = html.escape(a["nome"])
    # Sem selo "Ta no preco" sobreposto a capa: tampava o titulo
    # "DODOAGREGA..." (13/12/2026). Veredito fica no titulo da secao.
    img = capa(a)
    alt = html.escape(f"Dodoagrega achou uma opção melhor: {a['nome']}, "
                      f"{a['capa_loja'][0].lower()} {a['capa_loja'][1]} {a['capa_loja'][2]}, "
                      f"Mercado Livre {a['capa_online'][1]} {a['capa_online'][2]}, "
                      f"{a.get('prova', 'etiqueta do vídeo')} ao lado, "
                      f"selo {a['tag_local'].lower()} perto d{a.get('prova_curta', 'a etiqueta')} e selo Mercado Livre sobre o {a.get('produto_desc', 'produto')}")
    miolo = (f'<img src="{img}" alt="{alt}" loading="lazy" width="{LARGURA}" '
             f'height="{ALTURA}">')
    if a["url"]:
        imagem = (f'<a class="achado-img" href="{a["url"]}" target="_blank" '
                  f'rel="noopener sponsored" aria-label="Ver {nome} no Mercado Livre #publi">{miolo}</a>')
        if a.get("opcoes"):
            # Feedback 14/12/2026: mesmo produto em dois marketplaces,
            # um botao por opcao com preco claro nos dois (sem ganhos).
            botoes = "\n          ".join(
                f'<a class="achado-btn" href="{op["url"]}" target="_blank" '
                f'rel="noopener sponsored">Comprar no {html.escape(op["marketplace"])}'
                f'<br>{html.escape(op["preco"])} #publi</a>'
                if op["marketplace"] == "Mercado Livre" else
                f'<a class="achado-btn" href="{op["url"]}" target="_blank" '
                f'rel="noopener sponsored">Comprar na {html.escape(op["marketplace"])}'
                f'<br>{html.escape(op["preco"])} #publi</a>'
                for op in a["opcoes"])
            botao = f'<div class="achado-opcoes">\n          {botoes}\n        </div>'
        else:
            botao = (f'<a class="achado-btn" href="{a["url"]}" target="_blank" '
                     f'rel="noopener sponsored">{html.escape(a["botao"])}</a>')
    else:
        imagem = f'<span class="achado-img">{miolo}</span>'
        botao = (f'<span class="achado-btn off" aria-disabled="true">'
                 f'{html.escape(a["botao"])}</span>') if a["botao"] else ""
    data = a.get("data", "12/12/2026")
    if a.get("opcoes"):
        sub = "a partir de · duas opções online — pode mudar"
    elif a["url"]:
        sub = f"online, visto em {data} — pode mudar"
    else:
        sub = f"no supermercado, {data}"
    return f"""      <article class="achado-card">
        {etiqueta_svg(a)}
        {imagem}
        <span class="achado-nome">{nome}</span>
        <span class="achado-preco">{html.escape(a["preco"])}<small>{sub}</small></span>
        <span class="achado-txt">{html.escape(a["visto"])}</span>
        <span class="achado-txt">{html.escape(a["online"])}</span>
        {botao}
      </article>"""


def bloco():
    # Regra 13/12/2026: mais recente primeiro. Ordenacao estavel:
    # mesma data mantem a ordem relativa atual da lista.
    ordenados = sorted(ACHADOS,
                       key=lambda a: datetime.strptime(a["data"], "%d/%m/%Y"),
                       reverse=True)
    cards = "\n".join(card(a) for a in ordenados)
    return f"""<!-- ACHADOS:INICIO (gerado por gerar-secao-achados.py, nao editar a mao) -->
<section id="achados" class="section">
  <h2 class="section-title">🛒 ACHADOS COM LINK — TÁ NO PREÇO?</h2>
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
