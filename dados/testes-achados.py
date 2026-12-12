#!/usr/bin/env python3
"""Teste de regressao - secao "Achados com link" (metodo Akita).

Regras (12/12/2026): preco do video e registro com data; aviso
#publi/afiliado visivel (CONAR); so link de afiliado real gerado por
Douglas, nada de link inventado; card sem link nao tem botao de compra.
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

    for nome, preco in [("Cortador de unha Unhex", "R$ 15,90"),
                        ("Alicate de cutícula", "R$ 35,59"),
                        ("Pinça", "R$ 47,99")]:
        check(f"card {nome} com preco e data",
              nome in bloco and preco in bloco and "12/12/2026" in bloco)
    check("veredito ta no preco", "Tá no preço" in bloco)
    check("veredito nao ta no preco (pinca)", "Não tá no preço" in bloco)

    # So os links de afiliado reais gerados por Douglas; nenhum outro
    # href de compra inventado.
    hrefs = re.findall(r'href="([^"]+)"', bloco)
    check("so os links reais (cortador e alicate)",
          hrefs == ["https://meli.la/22ZLQy3", "https://meli.la/2ZSY3KW"],
          f"hrefs={hrefs}")
    check("links com rel sponsored",
          bloco.count('rel="noopener sponsored"') == 2)
    check("alicate com preco online e data",
          "Mundial 522 Classic" in bloco and "R$ 21,90" in bloco)
    check("sem botao desativado", "Link em breve" not in bloco)
    check("sem hotlink de CDN na secao",
          not re.search(r'src="https?://', bloco))
    check("imagem embutida local (data URI)", "data:image/jpeg;base64," in bloco)
    check("menu tem ACHADOS", 'href="#achados"' in html)
    check("bloco fora dos blocos do gerador de Shorts",
          html.find("ACHADOS:INICIO") > html.find('id="longos"'))

    print("\nFALHAS:", fails if fails else "nenhuma")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
