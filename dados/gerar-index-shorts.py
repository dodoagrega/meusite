#!/usr/bin/env python3
"""Regenera os cards de index-shorts.html a partir de ecossistema/dados.json (RSS).

Metodo Akita: a fonte da verdade e o dados.json; a pagina nao inventa video,
preco ou data. Titulos sao escapados (html.escape) antes de ir para o HTML.
So reescreve os dois blocos de cards; o resto da pagina fica intacto.
Rodar: python3 gerar-index-shorts.py
"""
import argparse, html, json, re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
DADOS = BASE / "dados.json"
# Local: a copia de trabalho e index-shorts.html. No repositorio, a pagina
# publicada e index.html na raiz; o workflow passa --site ../index.html.
SITE = BASE.parent / "index-shorts.html"

def data_br(iso):
    a, m, d = iso.split("-")
    return f"{d}/{m}/{a}"

def short_card(v):
    t = html.escape(v["titulo"], quote=True)
    # Capa vertical do Short (oar2, 9:16): hqdefault e paisagem e o
    # object-fit cortava o texto das laterais da capa (13/12/2026).
    # onerror volta para hqdefault se o oar2 nao existir.
    capa = v["thumbnail"].replace("hqdefault.jpg", "oar2.jpg")
    return f"""      <a class="short-card" href="{v['url']}" target="_blank" rel="noopener" data-formato="Short">
        <span class="short-thumb"><img src="{capa}" onerror="this.onerror=null;this.src='{v['thumbnail']}'" alt="{t}" loading="lazy"><span class="short-badge">SHORT</span></span>
        <span class="short-cat">{html.escape(v['categoria'])}</span>
        <span class="short-title">{t}</span>
        <span class="short-date">{data_br(v['data_publicacao'])}</span>
      </a>"""

def long_card(v):
    t = html.escape(v["titulo"], quote=True)
    return f"""      <a class="long-card" href="{v['url']}" target="_blank" rel="noopener" data-formato="Vídeo">
        <img src="{v['thumbnail']}" alt="{t}" loading="lazy">
        <span class="long-info"><span class="long-cat">{html.escape(v['categoria'])}</span><span class="long-title">{t}</span><span class="long-date">{data_br(v['data_publicacao'])} &middot; Vídeo longo</span></span>
      </a>"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", default=None, help="caminho da pagina a regenerar")
    opts = parser.parse_args()
    site = Path(opts.site) if opts.site else SITE
    dados = json.loads(DADOS.read_text(encoding="utf-8"))
    videos = dados["videos"]
    shorts = [v for v in videos if v["formato"] == "Short"]
    longos = [v for v in videos if v["formato"] != "Short"]
    page = site.read_text(encoding="utf-8")
    page, n1 = re.subn(r'(<div class="shorts-grid" id="shorts-grid">\n).*?(\n  </div>)',
                       lambda m: m.group(1) + "\n".join(short_card(v) for v in shorts) + m.group(2),
                       page, count=1, flags=re.S)
    page, n2 = re.subn(r'(<div class="longs-list" id="longs-list">\n).*?(\n  </div>)',
                       lambda m: m.group(1) + "\n".join(long_card(v) for v in longos) + m.group(2),
                       page, count=1, flags=re.S)
    if not (n1 and n2):
        print("ERRO: blocos de cards nao encontrados em index-shorts.html")
        return 1
    page = page.replace("<!-- DodoAgregaValor - index Shorts primeiro (NÃO PUBLICADO - aguardando aprovação do Douglas, 09/12/2026) -->",
                        "<!-- DodoAgregaValor - index Shorts primeiro (gerado de dados.json, ver gerar-index-shorts.py) -->")
    site.write_text(page, encoding="utf-8")
    print(f"{len(shorts)} Shorts + {len(longos)} longos escritos em {site}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
