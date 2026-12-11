#!/usr/bin/env python3
"""Troca a imagem central (hero) de index-shorts.html pelas capas dos Reels.

Pedido de Douglas (11/12/2026): a imagem central do site passa a ser as
imagens do Instagram dele, as 4 capas campeas em grade 2x2, cada uma
ligando para o Reel. Isso tambem resolve a pendencia antiga da imagem
central com logo que nunca subiu: as capas sao otimizadas (420px) e
embutidas como data URI base64, porque a ferramenta de publicacao do
GitHub so aceita texto e hotlink do CDN do Instagram expira. Nome/logo
continuam no cabecalho e no texto do hero. Texto escapado (html.escape).
Bloco entre marcadores HERO-REELS:INICIO/FIM, fora dos blocos que
gerar-index-shorts.py reescreve: sobrevive a regeneracao diaria.
Rodar: python3 gerar-secao-reels.py [--site caminho]
"""
import argparse, base64, html, io, re, sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("ERRO: Pillow nao instalado (pip install pillow)")
    sys.exit(1)

BASE = Path(__file__).resolve().parent
CAPAS = BASE.parent / "captacao" / "capas-reels"
SITE = BASE.parent / "index-shorts.html"
LARGURA, QUALIDADE = 420, 65

# Fonte da verdade: so Reels reais, link real ou perfil.
# Hortifruti: agendado 11/12/2026 12:30, sem URL publica na preparacao;
# link vai para o perfil ate postar, depois trocar pela URL do Reel.
REELS = [
    {"gancho": "De R$ 34 para R$ 45?", "capa": "capa-reel-baggio-v2.jpg",
     "url": "https://www.instagram.com/reel/DgzmUHdzUWS/",
     "alt": "Capa do Reel do café Baggio: subiu de 34 para 45 reais?"},
    {"gancho": "R$ 124 o quilo?", "capa": "capa-reel-cookies-v2.jpg",
     "url": "https://www.instagram.com/reel/DgzoSpHTu2j/",
     "alt": "Capa do Reel dos cookies a 124 reais o quilo"},
    {"gancho": "40% menos na mussarela?", "capa": "capa-reel-mussarela-v2.jpg",
     "url": "https://www.instagram.com/reel/DgztwORziTe/",
     "alt": "Capa do Reel da mussarela com 40 por cento a menos"},
    {"gancho": "Já vem pronto?", "capa": "capa-reel-hortifruti-v2.jpg",
     "url": "https://www.instagram.com/dodoagrega/",
     "alt": "Capa do Reel do hortifruti: já vem pronto?"},
]

CSS = """/* Hero: capas dos Reels no lugar da imagem central */
.hero-reels { display:grid; grid-template-columns:1fr 1fr; gap:10px; }
.hero-reel { position:relative; display:block; aspect-ratio:3/4; overflow:hidden; border-radius:12px; background:#111; text-decoration:none; }
.hero-reel img { width:100%; height:100%; object-fit:cover; display:block; }
.reel-badge { position:absolute; top:8px; left:8px; background:linear-gradient(45deg,#f09433,#e6683c,#dc2743,#cc2366,#bc1888); color:#fff; font-size:11px; font-weight:700; padding:3px 7px; border-radius:20px; }
.hero-reel-hook { position:absolute; left:0; right:0; bottom:0; padding:18px 10px 8px; color:#fff; font-weight:900; font-size:14px; line-height:1.25; background:linear-gradient(transparent,rgba(0,0,0,.82)); }"""


def capa_data_uri(nome):
    im = Image.open(CAPAS / nome).convert("RGB")
    im = im.resize((LARGURA, int(LARGURA * 16 / 9)))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=QUALIDADE, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def card(r):
    gancho = html.escape(r["gancho"], quote=True)
    alt = html.escape(r["alt"], quote=True)
    return f"""      <a class="hero-reel" href="{r['url']}" target="_blank" rel="noopener" aria-label="Ver no Instagram: {gancho}">
        <img src="{capa_data_uri(r['capa'])}" alt="{alt}" loading="lazy" width="420" height="747">
        <span class="reel-badge">REEL</span>
        <span class="hero-reel-hook">{gancho}</span>
      </a>"""


def bloco():
    cards = "\n".join(card(r) for r in REELS)
    return f"""<!-- HERO-REELS:INICIO (gerado por gerar-secao-reels.py, nao editar a mao) -->
  <div class="hero-image hero-reels" id="reels" role="group" aria-label="Reels no Instagram">
{cards}
  </div>
  <!-- HERO-REELS:FIM -->"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", default=None, help="caminho da pagina")
    opts = parser.parse_args()
    site = Path(opts.site) if opts.site else SITE
    page = site.read_text(encoding="utf-8")
    if ".hero-reels" not in page:
        page = page.replace(".section-note { opacity:.75; margin-top:4px; }",
                            ".section-note { opacity:.75; margin-top:4px; }\n" + CSS)
    novo = bloco()
    if "<!-- HERO-REELS:INICIO" in page:
        page, n = re.subn(r"<!-- HERO-REELS:INICIO.*?<!-- HERO-REELS:FIM -->",
                          lambda m: novo, page, count=1, flags=re.S)
    else:
        page, n = re.subn(r'<div class="hero-image"><img src="img/logocentral\.jpeg"[^>]*></div>',
                          lambda m: novo, page, count=1)
    if not n:
        print("ERRO: imagem central do hero nao encontrada")
        return 1
    if 'href="#reels"' not in page:
        page = page.replace('<a href="#longos">VÍDEOS LONGOS</a>',
                            '<a href="#reels">REELS</a>\n      <a href="#longos">VÍDEOS LONGOS</a>')
    site.write_text(page, encoding="utf-8")
    print(f"hero com {len(REELS)} capas de Reels escrito em {site} "
          f"({site.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
