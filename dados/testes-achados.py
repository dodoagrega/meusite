#!/usr/bin/env python3
"""Teste de regressao - secao "Achados com link" (metodo Akita).

Regras (12/12/2026): preco do video e registro com data; aviso
#publi/afiliado visivel (CONAR); so link de afiliado real gerado por
Douglas, nada de link inventado; card sem link nao tem botao de compra.
Feedback dele no mesmo dia (regressao): preco em destaque grande (capa
com placa + .achado-preco), imagem do card clicavel para o mesmo link
do botao, capa mesclando rosto do video com foto do produto e NUNCA
mostrar os ganhos dele (sem "ganhos"/percentual na secao). Feedback
seguinte: secao so com produtos mais baratos online (sem o
card "nao ta no preco") e verde no lugar do vermelho dominante.
Feedback 22h56 do mesmo dia: capa sem rosto grande, com frame da
etiqueta do video e titulo "Dodoagrega achou uma opcao melhor"
(refletido no alt das 2 capas). Feedback 23h01 do mesmo dia: tags
"na drogaria"/"no supermercado" e "nosso achado Mercado Livre"
nas capas (refletidas no alt). Feedback 13/12/2026 dele: etiqueta
animada SVG de vantagem em faixa propria acima da capa, loja x
online e quanto sai a menos, sem referencia externa. 13/12/2026 a
tarde: terceiro card, kit Herbissimo confirmado no navegador
(link certo dele, R$ 67,26 kit 12, R$ 5,61/pote x R$ 8,99 na
drogaria, foto do pote sem placas vizinhas, prova no leitor).
Feedback 13/12/2026 a tarde: preco da unidade claro dos dois lados
na miniatura (placa comparativa dividida loja x Mercado Livre).
Feedback seguinte dele: fotos do Herbissimo trocadas -- um pote na
prateleira da drogaria (nao a tela do leitor) e kit com 12 no
Mercado Livre, quantidade visivel na miniatura. Feedback seguinte
dele: ordem errada -- Achados sempre do mais recente para o mais
antigo (Herbissimo 13/12 primeiro, depois os de 12/12). Feedback
14/12/2026 dele: cortador com duas opcoes do mesmo produto
(Mercado Livre R$ 23,90 e Shopee R$ 25,99 frete gratis com cupom),
um botao por marketplace com preco nos dois, ordem preservada.
Uso: python3 testes-achados.py [caminho-da-pagina]
Sem argumento, testa a previa local se existir, senao index-shorts.html.
"""
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
PREVIEW = BASE.parent / "preview-achados.html"
LOCAL = BASE.parent / "index-shorts.html"
SITE = Path(sys.argv[1]) if len(sys.argv) > 1 else (PREVIEW if PREVIEW.exists() else LOCAL)

fails = []


def check(name, ok, detail=""):
    print(("PASS" if ok else "FAIL"), "-", name, ("| " + detail if detail else ""))
    if not ok:
        fails.append(name)


def main():
    html = SITE.read_text(encoding="utf-8")
    m = re.search(r"<!-- ACHADOS:INICIO(.*?)<!-- ACHADOS:FIM -->", html, re.S)
    check("bloco ACHADOS existe", bool(m))
    if not m:
        print("\nFALHAS:", fails)
        return 1
    bloco = m.group(1)

    check("secao com id achados", 'id="achados"' in bloco)
    check("aviso #publi visivel", "#publi" in bloco)
    check("aviso de afiliado/comissao", "afiliado" in bloco and "comissão" in bloco)
    check("preco online pode mudar", "pode mudar" in bloco)

    for nome, preco, data in [("Cortador de unha Unhex", "R$ 15,90", "12/12/2026"),
                              ("Alicate de cutícula", "R$ 35,59", "12/12/2026"),
                              ("Herbíssimo Tradicional", "R$ 8,99", "13/12/2026")]:
        check(f"card {nome} com preco e data",
              nome in bloco and preco in bloco and data in bloco)
    check("veredito ta no preco no titulo da secao", "TÁ NO PREÇO?" in bloco)
    check("sem card nao ta no preco", "Não tá no preço" not in bloco and "Pinça" not in bloco)
    check("so 3 cards", bloco.count('class="achado-card"') == 3)
    # Regressao 13/12/2026 (Douglas): ordem errada -- mais recente
    # primeiro. Herbissimo (13/12) antes de cortador e alicate (12/12,
    # ordem relativa atual preservada entre os antigos).
    pos_nomes = [bloco.find(n) for n in
                 ("Herbíssimo Tradicional", "Cortador de unha Unhex",
                  "Alicate de cutícula")]
    check("ordem mais recente primeiro (herbissimo, cortador, alicate)",
          all(p >= 0 for p in pos_nomes) and pos_nomes == sorted(pos_nomes),
          f"posicoes={pos_nomes}")

    # So os links de afiliado reais gerados por Douglas; nenhum outro
    # href de compra inventado.
    hrefs = re.findall(r'href="([^"]+)"', bloco)
    check("so os links reais, imagem + botoes (herbissimo, cortador x2 opcoes, alicate)",
          hrefs == ["https://meli.la/2jTTf7S", "https://meli.la/2jTTf7S",
                    "https://meli.la/22ZLQy3", "https://meli.la/22ZLQy3",
                    "https://s.shopee.com.br/115GCHWUQk",
                    "https://meli.la/2ZSY3KW", "https://meli.la/2ZSY3KW"],
          f"hrefs={hrefs}")
    check("links com rel sponsored",
          bloco.count('rel="noopener sponsored"') == 7)
    check("imagem clicavel nos 3 cards com link",
          len(re.findall(r'<a class="achado-img" href="https://meli\.la/', bloco)) == 3)
    check("preco em destaque nos 3 cards",
          bloco.count('class="achado-preco"') == 3
          and "R$ 23,90" in bloco and "R$ 25,99" in bloco
          and "R$ 21,90" in bloco
          and "R$ 67,26" in bloco and "R$ 5,61 por pote" in bloco)
    check("CSS do preco grande", ".achado-preco" in html and "font-size:34px" in html)
    check("sem ganhos/percentual dele na secao",
          "ganho" not in bloco.lower() and "%" not in bloco)
    check("alicate com preco online e data",
          "Mundial 522 Classic" in bloco and "R$ 21,90" in bloco)
    # Regressao 12/12/2026: dois botoes verdes mesmo texto, um sem
    # funcao (faixa HTML .achado-chamada acima do botao real). So um
    # botao clicavel por card; a faixa fica so dentro da capa.
    check("sem faixa HTML duplicada sem funcao",
          "achado-chamada" not in bloco and "achado-chamada" not in html)
    # Regressao 14/12/2026: cortador com duas opcoes -- um botao por
    # marketplace, preco claro nos dois, #publi nos dois; os outros
    # cards seguem com um botao so (sem duplicar faixa sem funcao).
    check("cortador com um botao por marketplace e preco nos dois",
          bloco.count("Comprar no Mercado Livre<br>R$ 23,90 #publi") == 1
          and bloco.count("Comprar na Shopee<br>R$ 25,99 #publi") == 1
          and bloco.count('class="achado-opcoes"') == 1
          and "frete grátis com cupom" in bloco
          and "visto em 14/12/2026" in bloco)
    check("um botao de compra com #publi por card simples",
          bloco.count("Compre sem sair de casa #publi") == 2
          and bloco.count('class="achado-btn"') == 4)
    check("sem botao desativado", "Link em breve" not in bloco)
    check("sem hotlink de CDN na secao",
          not re.search(r'src="https?://', bloco))
    check("capas com titulo novo e prova no alt",
          bloco.count("Dodoagrega achou uma opção melhor") == 3
          and bloco.count("etiqueta do vídeo") == 2
          and "um pote na prateleira da drogaria, preço provado no leitor do vídeo" in bloco
          and "SUMIU MEU" not in bloco and "PREÇO A CONFIRMAR" not in bloco
          and "1qgWtmy" not in bloco)
    check("selos local perto da prova e Mercado Livre no alt",
          "selo na drogaria perto da etiqueta" in bloco
          and "selo no supermercado perto da etiqueta" in bloco
          and "selo na drogaria perto da prateleira" in bloco
          and bloco.count("selo Mercado Livre sobre o produto") == 2
          and "selo Mercado Livre sobre o kit com 12 potes" in bloco)
    check("3 capas embutidas locais (data URI)",
          bloco.count("data:image/jpeg;base64,") == 3)
    check("herbissimo kit confirmado com frete e clique extra sinalizado",
          "Kit 12 Herbíssimo Tradicional Pote 55g" in bloco
          and "frete grátis" in bloco and "Ir para produto" in bloco
          and "R$ 17,98" in bloco)
    css = re.search(r"/\* Achados com link: cards de afiliado \*/(.*?)\.achados-aviso", html, re.S)
    css = css.group(1) if css else ""
    check("botao verde, sem vermelho dominante",
          css.count("background:#0a7d2c") >= 1 and "#c00" not in css
          and "ff2a1a" not in css.lower())
    # Regressao 13/12/2026 (print do Douglas): "conjunto maos + pes"
    # encostava/cortava na borda inferior da placa da capa. O texto da
    # placa comparativa (caixas y 569..725 na capa 560x747) precisa
    # terminar com margem antes da borda inferior (719).
    try:
        from PIL import Image
        margens = []
        caixas_ok = []
        for slug in ("cortador", "alicate", "herbissimo"):
            capa = BASE.parent / "captacao" / "achados" / f"capa-achado-{slug}.jpg"
            px = Image.open(capa).convert("RGB")
            linhas_texto = [
                y for y in range(580, 716)
                if sum(1 for x in range(40, 521)
                       if sum(px.getpixel((x, y))) > 450) > 5]
            margens.append(719 - max(linhas_texto) if linhas_texto else 0)
            esq, dir_ = px.getpixel((40, 590)), px.getpixel((520, 590))
            caixas_ok.append(sum(esq) < 120
                             and dir_[1] > 90 and dir_[1] > dir_[0] + 60)
        check("texto da placa com margem da borda inferior",
              all(m >= 14 for m in margens), f"margens={margens}px")
        # Regressao 13/12/2026 a tarde (capa do Herbissimo): na
        # miniatura nao ficava claro o preco da unidade dos dois
        # lados. Placa dividida: caixa escura da loja a esquerda e
        # caixa verde do Mercado Livre a direita, unidade grande.
        check("placa comparativa dividida loja x online nas 3 capas",
              all(caixas_ok), f"caixas={caixas_ok}")
        # Regressao 13/12/2026 (pedido do Douglas): fotos do
        # Herbissimo -- esquerda um pote na prateleira (sem a tela
        # azul do leitor) e direita o kit com 12 (grade 3x4 de potes
        # verdes: verde presente nas 4 fileiras da imagem online).
        capa_h = BASE.parent / "captacao" / "achados" / "capa-achado-herbissimo.jpg"
        pxh = Image.open(capa_h).convert("RGB")
        azul_leitor = sum(
            1 for y in range(200, 460) for x in range(24, 305)
            if (p := pxh.getpixel((x, y)))[2] > 150 and p[2] > p[0] + 50)
        fileiras_verdes = []
        for faixa_y in range(4):
            y0 = 215 + faixa_y * 62
            fileiras_verdes.append(sum(
                1 for y in range(y0, y0 + 55) for x in range(340, 545)
                if (p := pxh.getpixel((x, y)))[1] > 70
                and p[1] > p[0] + 25 and p[1] > p[2] + 15))
        check("herbissimo: um pote na prateleira, sem tela do leitor",
              azul_leitor < 2000, f"azul_leitor={azul_leitor}px")
        check("herbissimo: kit 12 visivel nas 4 fileiras online",
              all(v > 800 for v in fileiras_verdes),
              f"verde_por_fileira={fileiras_verdes}")
    except ImportError:
        check("texto da placa com margem da borda inferior", False,
              "Pillow indisponivel para conferir a capa")
        check("placa comparativa dividida loja x online nas 3 capas", False,
              "Pillow indisponivel para conferir a capa")
        check("herbissimo: um pote na prateleira, sem tela do leitor", False,
              "Pillow indisponivel para conferir a capa")
        check("herbissimo: kit 12 visivel nas 4 fileiras online", False,
              "Pillow indisponivel para conferir a capa")
    check("preco da unidade dos dois lados no alt das capas",
          "na drogaria R$ 15,90 cada um, Mercado Livre R$ 23,90 conjunto mãos + pés" in bloco
          and "no supermercado R$ 35,59 cada um, Mercado Livre R$ 21,90 cada um" in bloco
          and "na drogaria R$ 8,99 por pote, Mercado Livre R$ 5,61 por pote · kit R$ 67,26" in bloco)
    # Regressao 13/12/2026 (print do Douglas): o titulo "OPCAO MELHOR"
    # ficava sobreposto a borda superior do frame da etiqueta. Mede nos
    # pixels: topo do frame = primeira linha com a borda amarela quase
    # continua (x 14..314); fim do titulo = ultima linha acima dela com
    # amarelo do texto (>3 px). Respiro minimo de 12 px entre os dois.
    try:
        from PIL import Image
        respiros = []
        for slug in ("cortador", "alicate", "herbissimo"):
            capa = BASE.parent / "captacao" / "achados" / f"capa-achado-{slug}.jpg"
            px = Image.open(capa).convert("RGB")

            def amarelo(p):
                return p[0] > 180 and p[1] > 170 and p[2] < 110

            topo = next(
                (y for y in range(120, 300)
                 if sum(1 for x in range(14, 315)
                        if amarelo(px.getpixel((x, y)))) > 250), None)
            fim_titulo = max(
                (y for y in range(100, topo or 100)
                 if sum(1 for x in range(40, 521)
                        if amarelo(px.getpixel((x, y)))) > 3), default=None)
            respiros.append(topo - fim_titulo - 1
                            if topo is not None and fim_titulo is not None else 0)
        check("titulo com respiro do frame da etiqueta",
              all(r >= 12 for r in respiros), f"respiros={respiros}px")
    except ImportError:
        check("titulo com respiro do frame da etiqueta", False,
              "Pillow indisponivel para conferir a capa")
    # Regressao 13/12/2026: etiqueta animada de vantagem (SVG inline)
    # em faixa propria acima da capa de cada card, sem sobrepor a capa
    # e sem referencia externa; valores loja/online/a menos honestos.
    svgs = re.findall(r'<svg class="achado-etiqueta".*?</svg>', bloco, re.S)
    check("etiqueta SVG de vantagem nos 3 cards", len(svgs) == 3,
          f"svgs={len(svgs)}")
    check("etiqueta herbissimo drogaria x kit x a menos por pote",
          len(svgs) == 3 and "NA DROGARIA" in svgs[0]
          and "R$ 8,99/POTE" in svgs[0] and "KIT 12" in svgs[0]
          and "R$ 67,26" in svgs[0] and "R$ 5,61/POTE" in svgs[0]
          and "R$ 3,38 A MENOS POR POTE" in svgs[0])
    check("etiqueta cortador loja x online x a menos",
          len(svgs) == 3 and "2 NA DROGARIA" in svgs[1]
          and "R$ 31,80" in svgs[1] and "KIT MERCADO LIVRE" in svgs[1]
          and "R$ 23,90" in svgs[1] and "R$ 7,90 A MENOS" in svgs[1])
    check("etiqueta alicate loja x online x a menos",
          len(svgs) == 3 and "NO SUPERMERCADO" in svgs[2]
          and "R$ 35,59" in svgs[2] and "MERCADO LIVRE" in svgs[2]
          and "R$ 21,90" in svgs[2] and "R$ 13,69 A MENOS" in svgs[2])
    check("etiqueta sem referencia externa",
          all("<image" not in s and "href" not in s
              and not re.search(r'(?:src|url\()\s*["\']?https?://', s)
              for s in svgs))
    pos_etiqueta = [m.start() for m in re.finditer(r'class="achado-etiqueta"', bloco)]
    pos_imagem = [m.start() for m in re.finditer(r'class="achado-img"', bloco)]
    check("etiqueta em faixa propria acima da capa",
          len(pos_etiqueta) == 3 and len(pos_imagem) == 3
          and all(e < i for e, i in zip(pos_etiqueta, pos_imagem)))
    check("animacao da etiqueta no CSS com reduced-motion",
          "@keyframes etq-destaque-online" in html
          and "prefers-reduced-motion" in html)
    check("menu tem ACHADOS", 'href="#achados"' in html)
    check("bloco fora dos blocos do gerador de Shorts",
          html.find("ACHADOS:INICIO") > html.find('id="longos"'))

    print("\nFALHAS:", fails if fails else "nenhuma")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
