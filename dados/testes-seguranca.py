# Testes de seguranca - DodoAgregaValor / site de dados
# Roda localmente, sem enviar nada. Retorna 0 se todos passarem.
import json, re, sys, pathlib
base = pathlib.Path(__file__).parent
fails = []
def check(name, ok, detalhe=""):
    print(("PASS" if ok else "FAIL"), "-", name, detalhe)
    if not ok: fails.append(name)

# REGRESSAO 2026-12-10: o teste varria TODOS os arquivos da pasta, inclusive
# notas internas de trabalho (ex.: formatos-gringa.md citava um mercado),
# e falhava por palavra que nunca vai para o site. Escopo correto: so os
# arquivos que podem ser publicados.
files = [base / n for n in ("index.html", "dados.json", "dados.csv", "coletar.py", "atualizar-dados.yml")]
# A pagina publicada (local index-shorts.html, repo ../index.html) tambem
# entra no escopo: e ela que vai ao ar com as capas embutidas.
for cand in (base.parent / "index-shorts.html", base.parent / "index.html"):
    if cand.is_file() and cand not in files:
        files.append(cand)
text = ""
for p in files:
    if p.is_file():
        text += p.read_text(encoding="utf-8", errors="ignore") + "\n"
# REGRESSAO 2026-12-11: capas embutidas em base64 geram substrings
# aleatorias (ex.: "cpf") que nao sao texto publicado. Data URIs saem
# da varredura; o resto da pagina continua varrido inteiro.
text = re.sub(r"data:image/[a-z]+;base64,[A-Za-z0-9+/=]+", "data:image", text)

# 1. Sem segredos
check("sem api_key/senha/token/secret", not re.search(r"(?i)(api[_-]?key|password|senha|secret|private[_-]?key|bearer|access[_-]?token)\s*[:=]", text))
# 2. Sem dados privados
check("sem esposa/Carrefour/CPF/email/telefone", not re.search(r"(?i)(esposa|carrefour|cpf)", text) and not re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text))
# 3. dados.json so campos publicos
d = json.loads((base/"dados.json").read_text(encoding="utf-8"))
permitidos = {"tipo","youtube_id","titulo","data_publicacao","url","thumbnail","views","categoria","formato"}
check("dados.json so campos publicos", all(set(v.keys()) <= permitidos for v in d["videos"]))
check("dados.json urls so youtube/ytimg", all(v["url"].startswith("https://www.youtube.com/") and v["thumbnail"].startswith("https://i.ytimg.com/") for v in d["videos"]))
# 4. coletor.py so le RSS, nao envia dados
c = (base/"coletar.py").read_text(encoding="utf-8")
check("coletor so faz GET no RSS do YouTube", "youtube.com/feeds/videos.xml" in c and "POST" not in c and "requests.post" not in c)
check("coletor sem credencial", "key" not in c.lower() or "api" not in c.lower())
# 5. index.html sem formulario, sem script externo, sem rastreador
# REGRESSAO 2026-12-14: no repositorio a pagina publicada e ../index.html
# (dados/ so tem scripts e dados); ler base/"index.html" quebrava o
# workflow diario com FileNotFoundError antes de publicar qualquer coisa.
_pagina = next((c for c in (base.parent/"index.html", base.parent/"index-shorts.html", base/"index.html") if c.is_file()), None)
h = _pagina.read_text(encoding="utf-8") if _pagina else ""
# Mesma regressao das capas em base64: substrings aleatorias (ex.: "gtag")
# nao sao rastreador; data URIs saem antes das checagens da pagina.
h = re.sub(r"data:image/[a-z]+;base64,[A-Za-z0-9+/=]+", "data:image", h)
check("index sem <form>", "<form" not in h.lower())
check("index sem script externo", not re.search(r'<script[^>]+src=', h))
check("index sem analytics/tracker", not re.search(r"(?i)(google-analytics|gtag|facebook\.net|pixel)", h))
# 6. XSS: titulos nao podem ir crus para innerHTML
check("index escapa titulos antes de innerHTML (sem ${titulo} cru)", "${v.titulo}" not in h)
print()
print("FALHAS:", fails if fails else "nenhuma")
sys.exit(1 if fails else 0)
