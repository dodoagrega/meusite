# DodoAgregaValor - coletor simples (sem chave, sem custo)
# Fonte: RSS oficial do YouTube. Roda todo dia no GitHub Actions.
# Saida: dados.json + dados.csv - faceis de raspar e importar na planilha.
import urllib.request, xml.etree.ElementTree as ET, json, csv
CHANNEL_ID="UCcCYh42AVJNKyVK_Wjy-E3w"
URL=f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
NS={'a':'http://www.w3.org/2005/Atom','yt':'http://www.youtube.com/xml/schemas/2015','m':'http://search.yahoo.com/mrss/'}
def categoria(t):
    t=t.lower()
    if "feira" in t: return "FEIRA"
    if any(k in t for k in ["coxinha","pão","comer","café","steak"]): return "COMIDA"
    return "SUPERMERCADO"
def main():
    req=urllib.request.Request(URL, headers={"User-Agent":"Mozilla/5.0"})
    root=ET.fromstring(urllib.request.urlopen(req, timeout=20).read())
    videos=[]
    for e in root.findall('a:entry', NS):
        vid=e.find('yt:videoId', NS).text
        title=e.find('a:title', NS).text
        link=e.find('a:link', NS).get('href')
        stats=e.find('m:group/m:community/m:statistics', NS)
        videos.append({"tipo":"video","youtube_id":vid,"titulo":title,"data_publicacao":e.find('a:published', NS).text[:10],"url":link,"thumbnail":f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg","views":int(stats.get('views')) if stats is not None else None,"categoria":categoria(title),"formato":"Short" if "/shorts/" in link else "Vídeo"})
    out={"canal":"DodoAgregaValor","channel_id":CHANNEL_ID,"fonte":"YouTube RSS oficial","videos":videos,"comunidade":[],"comentarios":[]}
    json.dump(out, open("dados.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
    with open("dados.csv","w",newline='',encoding="utf-8") as f:
        w=csv.DictWriter(f, fieldnames=list(videos[0].keys())); w.writeheader(); w.writerows(videos)
    print(f"{len(videos)} videos coletados")
if __name__=="__main__": main()
