#!/usr/bin/env python3
"""Teste de regressão — site Shorts primeiro (método Akita).
Regra: a página mostra os Shorts antes dos vídeos longos, sem inventar
vídeo, preço ou data. Fonte da verdade: ecossistema/dados.json (RSS).
Rodar: python3 testes-shorts-site.py
"""
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
# Local: a copia de trabalho e index-shorts.html. No repositorio, a pagina
# publicada e index.html na raiz (BASE.parent / "index.html").
LOCAL = Path("/home/hatch/workspace/goals/dodoagrega-site/index-shorts.html")
SITE = LOCAL if LOCAL.exists() else BASE.parent / "index.html"
DADOS = BASE / "dados.json"

fails = []


def check(name, ok, detail=""):
    print(("PASS" if ok else "FAIL"), "-", name, ("| " + detail if detail else ""))
    if not ok:
        fails.append(name)


def main():
    dados = json.loads(DADOS.read_text(encoding="utf-8"))
    videos = dados["videos"]
    shorts = [v for v in videos if v["formato"] == "Short"]
    longos = [v for v in videos if v["formato"] == "Vídeo"]
    html = SITE.read_text(encoding="utf-8")

    check("dados.json tem 15 vídeos", len(videos) == 15, f"total={len(videos)}")
    check("dados.json tem 13 Shorts", len(shorts) == 13, f"shorts={len(shorts)}")
    check("dados.json tem 2 longos", len(longos) == 2, f"longos={len(longos)}")

    # Seções existem e Shorts vem antes de Longos no arquivo
    pos_shorts = html.find('id="shorts"')
    pos_longos = html.find('id="longos"')
    check("seção SHORTS existe", pos_shorts > 0)
    check("seção VÍDEOS LONGOS existe", pos_longos > 0)
    check("seção SHORTS aparece antes de VÍDEOS LONGOS",
          0 < pos_shorts < pos_longos)

    # Recorta cada seção pelo marcador da próxima seção / fim
    shorts_html = html[pos_shorts:pos_longos]
    longos_html = html[pos_longos:]

    # Todos os Shorts do dados.json estão na seção de Shorts
    faltando = [v["youtube_id"] for v in shorts
                if v["youtube_id"] not in shorts_html]
    check("todos os 13 Shorts estão na seção de Shorts",
          not faltando, f"faltando={faltando}")

    # Nenhum vídeo longo está na seção de Shorts
    vazados = [v["youtube_id"] for v in longos
               if v["youtube_id"] in shorts_html]
    check("nenhum vídeo longo está na seção de Shorts",
          not vazados, f"vazados={vazados}")

    # Todos os longos estão na seção de longos
    faltando_longos = [v["youtube_id"] for v in longos
                       if v["youtube_id"] not in longos_html]
    check("todos os 2 longos estão na seção de longos",
          not faltando_longos, f"faltando={faltando_longos}")

    # Links: cada card aponta para a URL do YouTube do dados.json
    links_errados = [v["youtube_id"] for v in videos
                     if v["url"] not in html]
    check("todos os 15 cards ligam para a URL do YouTube do dados.json",
          not links_errados, f"sem link={links_errados}")

    # Links do canal / redes corretos, sem o handle antigo @dodoagrega sozinho
    check("link do YouTube é @dodoagregavalor",
          "youtube.com/@dodoagregavalor" in html)
    check("link do Instagram é @dodoagrega",
          "instagram.com/dodoagrega" in html)
    check("link do WhatsApp mantido",
          "whatsapp.com/channel/0029Va905sN6WaKuszqVhh3P" in html)
    check("sem link para o handle antigo @dodoagrega no YouTube",
          "youtube.com/@dodoagrega\"" not in html
          and "youtube.com/@dodoagrega " not in html)

    # Filtro Shorts / Longos presente
    check("filtro Todos / Shorts / Vídeos longos presente",
          all(t in html for t in ('data-filtro="todos"',
                                   'data-filtro="Short"',
                                   'data-filtro="Vídeo"')))

    # Hero com o foco novo
    check("hero fala de Shorts e de mensagem primeiro",
          "Shorts documentais" in html and "mensagem primeiro" in html
          and "preço só como prova" in html)

    # Nenhum youtube_id na página que não esteja no dados.json.
    # Regressão 12/12/2026: o base64 das capas novas dos Achados gerou
    # "vi/OK5KAS8xCX4" dentro do data URI e derrubou este teste (mesma
    # classe do bug "cpf" no teste de segurança). Remover data URIs
    # antes de varrer; o resto da página continua varrido inteiro.
    html_sem_data_uri = re.sub(r"data:image/[^\"']+", "", html)
    ids_pagina = set(re.findall(r"(?:vi/|shorts/|watch\?v=)([A-Za-z0-9_-]{11})",
                                html_sem_data_uri))
    ids_dados = {v["youtube_id"] for v in videos}
    extras = ids_pagina - ids_dados
    check("nenhum vídeo inventado na página",
          not extras, f"extras={sorted(extras)}")

    # Hero: capas dos Reels no lugar da imagem central (11/12/2026)
    check("hero sem imagem central antiga", "logocentral" not in html)
    check("hero com grade de Reels", 'class="hero-image hero-reels"' in html)
    for url in ("instagram.com/reel/Dg-CPHPPXrR",
                "instagram.com/reel/Dg-B6n5PkLo",
                "instagram.com/reel/Dg-Bo3uT9KA",
                "instagram.com/reel/Dg9m9L3ud6F"):
        check(f"hero liga para {url}", url in html)
    # >= 4: hero (4 capas) + secao Achados com imagem local embutida (12/12/2026)
    check("capas embutidas, sem hotlink do CDN do Instagram",
          html.count("data:image/jpeg;base64,") >= 4
          and "cdninstagram" not in html)
    check("capas com alt text", html.count('alt="Capa do Reel') == 4)

    # Regressão 13/12/2026: no celular (~390px) a página estourava a
    # largura — .hero h1 fixo em 3.7rem no @media de css/teste.css não
    # cabia "DODOAGREGAVALOR" e .nav-links não quebrava (menu cortado,
    # rolagem horizontal). O bloco MOBILE-FIX no <style> da página
    # (depois do CSS externo) precisa continuar presente.
    check("mobile: bloco MOBILE-FIX presente", "MOBILE-FIX:INICIO" in html)
    check("mobile: título hero com clamp responsivo",
          ".hero h1 { font-size:clamp(2.3rem,10.5vw,6rem)" in html)
    check("mobile: menu quebra de linha",
          ".nav-links { flex-wrap:wrap" in html)
    check("mobile: sem rolagem horizontal",
          "overflow-x:clip" in html)
    check("mobile: grades não forçam largura mínima maior que a tela",
          "minmax(min(160px,100%),1fr)" in html
          and "minmax(min(220px,100%),1fr)" in html)

    # Regressão 13/12/2026 (print do site inteiro): a regra .hero em
    # 2 colunas sem media query anulava o empilhamento mobile — título
    # quebrando no meio das palavras, capas de Reels espremidas,
    # botões sociais estreitos. Hero empilha até 1100px.
    check("mobile: hero empilha (1 coluna até 1100px)",
          "@media (max-width:1100px)" in html
          and ".hero { grid-template-columns:minmax(0,1fr); }" in html)
    check("mobile: hero sem 2 colunas forçadas fora de media query",
          "grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr)" not in html)
    check("mobile: título hero não quebra no meio da palavra",
          ".hero h1 { font-size:clamp(2.3rem,10.5vw,6rem); overflow-wrap:normal; }" in html)
    check("mobile: botões sociais alinhados em largura total",
          ".hero-buttons a { flex:1 1 0; text-align:center;" in html)
    # Capas de Shorts cortadas nas laterais: hqdefault é paisagem.
    # Capa vertical oar2 com fallback e object-fit:contain (inteira).
    check("shorts: capa vertical oar2 em todos os cards",
          html.count("/oar2.jpg") == len(shorts) and len(shorts) > 0)
    check("shorts: fallback hqdefault se oar2 não existir",
          html.count("onerror=") >= len(shorts))
    check("shorts: capa inteira sem crop (object-fit:contain)",
          ".short-thumb img { width:100%; height:100%; object-fit:contain;" in html)
    # Selo "Tá no preço" sobreposto tampava o título da capa dos Achados.
    check("achados: sem selo sobreposto à capa",
          "achado-veredito" not in html)

    print()
    if fails:
        print(f"{len(fails)} teste(s) falhou(ram): {fails}")
        return 1
    print("Todos os testes passaram.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
