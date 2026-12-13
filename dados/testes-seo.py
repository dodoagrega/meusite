#!/usr/bin/env python3
"""Teste de regressão — SEO da página inicial (método Akita).

Garante o básico de SEO sem perder o que já está bom: title/description
com o posicionamento, canonical, Open Graph/Twitter, dados estruturados,
um único h1, títulos de seção como h2 e alt em todas as imagens.
Rodar: python3 testes-seo.py [arquivo.html]
Padrão: preview-seo.html (prévia); ao publicar, passar index-shorts.html.
"""
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SITE = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE.parent / "preview-seo.html"

fails = []


def check(name, ok, detail=""):
    print(("PASS" if ok else "FAIL"), "-", name, ("| " + detail if detail else ""))
    if not ok:
        fails.append(name)


def meta(html, attr, value):
    m = re.search(rf'<meta {attr}="{re.escape(value)}" content="([^"]*)"', html)
    return m.group(1) if m else None


def main():
    html = SITE.read_text(encoding="utf-8")

    title = re.search(r"<title>([^<]+)</title>", html)
    title = title.group(1) if title else ""
    check("title com marca e posicionamento", "DodoAgregaValor" in title and "caçador de promoções" in title.lower(), title)
    check("title até 60 caracteres", 0 < len(title) <= 60, f"len={len(title)}")

    desc = meta(html, "name", "description") or ""
    check("description com preço provado na etiqueta", "preço provado na etiqueta" in desc)
    check("description entre 120 e 165 caracteres", 120 <= len(desc) <= 165, f"len={len(desc)}")

    check("canonical para a raiz", '<link rel="canonical" href="https://dodoagrega.com.br/">' in html)
    check("robots index, follow", meta(html, "name", "robots") == "index, follow")
    check("lang pt-BR", '<html lang="pt-BR">' in html)
    check("viewport mobile", 'name="viewport"' in html)

    for prop in ["og:title", "og:description", "og:type", "og:url", "og:image", "og:site_name", "og:locale"]:
        check(f"Open Graph {prop}", meta(html, "property", prop) is not None)
    for name in ["twitter:card", "twitter:title", "twitter:description", "twitter:image"]:
        check(f"Twitter {name}", meta(html, "name", name) is not None)

    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    ok_ld = False
    if m:
        try:
            graph = json.loads(m.group(1)).get("@graph", [])
            types = {item.get("@type") for item in graph}
            ok_ld = {"WebSite", "Organization"} <= types
        except json.JSONDecodeError:
            ok_ld = False
    check("dados estruturados WebSite + Organization (JSON válido)", ok_ld)

    check("um único h1", len(re.findall(r"<h1[ >]", html)) == 1)
    check("títulos de seção como h2", len(re.findall(r'<h2 class="section-title">', html)) >= 3)

    imgs = re.findall(r"<img[^>]*>", html)
    sem_alt = [i for i in imgs if not re.search(r'alt="[^"]+"', i)]
    check("todas as imagens com alt", len(sem_alt) == 0, f"imgs={len(imgs)} sem_alt={len(sem_alt)}")

    print()
    if fails:
        print(f"{len(fails)} FALHA(S):", ", ".join(fails))
        sys.exit(1)
    print("SEO OK")


if __name__ == "__main__":
    main()
