# Testes do coletor - Passo 2, metodo Akita
# Compara dados.json/dados.csv gerados com o RSS oficial do YouTube, ao vivo.
import json, csv, sys, pathlib, urllib.request, xml.etree.ElementTree as ET
base = pathlib.Path(__file__).parent
fails=[]
def check(name, ok, detalhe=""):
    print(("PASS" if ok else "FAIL"), "-", name, detalhe)
    if not ok: fails.append(name)
d=json.loads((base/"dados.json").read_text(encoding="utf-8"))
rows=list(csv.DictReader(open(base/"dados.csv", encoding="utf-8")))
check("15 videos no JSON", len(d["videos"])==15, f"achados: {len(d['videos'])}")
check("CSV com 15 linhas, igual ao JSON", len(rows)==len(d["videos"]))
check("IDs unicos, sem duplicar", len(set(v["youtube_id"] for v in d["videos"]))==len(d["videos"]))
check("todos com titulo, data, url, thumbnail e views", all(v["titulo"] and v["data_publicacao"] and v["url"] and v["thumbnail"] and isinstance(v["views"], int) for v in d["videos"]))
check("datas em ordem decrescente", [v["data_publicacao"] for v in d["videos"]] == sorted([v["data_publicacao"] for v in d["videos"]], reverse=True))
check("CSV e JSON com os mesmos IDs, na mesma ordem", [r["youtube_id"] for r in rows]==[v["youtube_id"] for v in d["videos"]])
# comparacao ao vivo com o RSS
req=urllib.request.Request("https://www.youtube.com/feeds/videos.xml?channel_id=UCcCYh42AVJNKyVK_Wjy-E3w", headers={"User-Agent":"Mozilla/5.0"})
root=ET.fromstring(urllib.request.urlopen(req, timeout=20).read())
NS={'a':'http://www.w3.org/2005/Atom','yt':'http://www.youtube.com/xml/schemas/2015'}
rss=[(e.find('yt:videoId', NS).text, e.find('a:title', NS).text, e.find('a:published', NS).text[:10]) for e in root.findall('a:entry', NS)]
local=[(v["youtube_id"], v["titulo"], v["data_publicacao"]) for v in d["videos"]]
check("JSON igual ao RSS ao vivo (id, titulo, data)", local==rss, f"rss: {len(rss)}")
print()
print("FALHAS:", fails if fails else "nenhuma")
sys.exit(1 if fails else 0)
