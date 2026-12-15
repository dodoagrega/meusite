#!/usr/bin/env python3
"""Regressao 15/12/2026: galeria de Reels congelada em 11/12.
Falha se hero voltar aos Reels antigos ou divergir da lista atual.
Rodar: python3 testes-reels.py [../index.html]"""
import re, sys
from pathlib import Path
ESPERADOS=[("Selo de oferta, leitor outro preço?","https://www.instagram.com/reel/Dg-CPHPPXrR/"),("R$ 334,99 o quilo?","https://www.instagram.com/reel/Dg-B6n5PkLo/"),("De R$ 3,69 por R$ 1,97?","https://www.instagram.com/reel/Dg-Bo3uT9KA/"),("O barato mora embaixo?","https://www.instagram.com/reel/Dg9m9L3ud6F/")]
ANTIGOS={"DgzmUHdzUWS","DgzoSpHTu2j","DgztwORziTe","Dgz2pneT4TX"}
path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent.parent/"index.html"
html=path.read_text(encoding="utf-8")
hooks=re.findall(r'hero-reel-hook">([^<]+)',html)
urls=re.findall(r'href="(https://www\.instagram\.com/reel/[\w-]+/)"',html)
erros=[]
if hooks!=[h for h,_ in ESPERADOS]: erros.append(f"hooks divergem: {hooks}")
if urls!=[u for _,u in ESPERADOS]: erros.append(f"urls divergem: {urls}")
if any(a in html for a in ANTIGOS): erros.append("Reel antigo de 11/12 voltou ao hero")
if erros:
    print("FALHOU testes-reels:"); [print("-",e) for e in erros]; sys.exit(1)
print("OK testes-reels: galeria 15/12, ordem e URLs conferidas")
