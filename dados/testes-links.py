# Testes de links - regressao do bug "links quebrados"
# Regra Akita: todo video do index.html precisa existir no video.html,
# senao o clique mostra "Video nao encontrado".
import re, sys, pathlib, unicodedata
def slug(t):
    t=unicodedata.normalize("NFD", t.lower())
    t=''.join(c for c in t if unicodedata.category(c)!='Mn')
    t=re.sub(r'[^a-z0-9]+','-',t).strip('-')
    return t
def ids_e_titulos(path):
    txt=pathlib.Path(path).read_text(encoding="utf-8")
    return re.findall(r'youtubeId:\s*"([^"]+)"', txt), re.findall(r'titulo:\s*"([^"]+)"', txt)
idx_ids, idx_tit = ids_e_titulos("/home/hatch/workspace/your_files/dodoagregavalor-novo-site-index.html")
vid_ids, vid_tit = ids_e_titulos("/home/hatch/workspace/goals/dodoagrega-site/video-novo.html")
fails=[]
def check(n, ok, d=""):
    print(("PASS" if ok else "FAIL"), "-", n, d)
    if not ok: fails.append(n)
check("index tem 7 videos", len(idx_ids)==7, str(idx_ids))
check("video.html tem os mesmos 7 IDs", set(idx_ids)==set(vid_ids), f"index={idx_ids} video={vid_ids}")
check("video.html tem os mesmos 7 titulos", set(idx_tit)==set(vid_tit))
check("todo slug do index existe no video.html", all(slug(t) in [slug(x) for x in vid_tit] for t in idx_tit))
check("sem video antigo de maio no video.html", "w-OlYNX9ABE" not in vid_ids)
print()
print("FALHAS:", fails if fails else "nenhuma")
sys.exit(1 if fails else 0)
