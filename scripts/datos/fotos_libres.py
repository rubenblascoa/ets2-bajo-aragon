"""Fotos con licencia libre de Wikimedia Commons, para mirarlas al hacer cada sitio (etapa 5B). Van a salida/web/commons, fuera de git, con autor y licencia en creditos.csv.
Uso: python scripts/datos/fotos_libres.py categoria "Lonja de Alcañiz" ...      lista lo que hay
     python scripts/datos/fotos_libres.py bajar lista.txt                       un titulo "File:..." por linea"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8"); D = "salida/web/commons/"
def pide(u):
    for k in range(5):
        try: time.sleep(1.5); return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "photo-viewer/1.0"}), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(15*(k+1))
    raise SystemExit("el servidor pide esperar")
q = lambda **k: json.loads(pide("https://commons.wikimedia.org/w/api.php?format=json&"+urllib.parse.urlencode(k)))
if sys.argv[1] == "categoria":
    for c in sys.argv[2:]: print("##", c); [print("  ", m["title"]) for m in q(action="query", list="categorymembers", cmtitle="Category:"+c, cmlimit=200)["query"]["categorymembers"]]
else:
    F = [l.strip() for l in open(sys.argv[2], encoding="utf-8") if l.strip()]; os.makedirs(D, exist_ok=True)
    with open(D+"creditos.csv", "a", encoding="utf-8") as sal:
        for i in range(0, len(F), 20):
            for p in q(action="query", titles="|".join(F[i:i+20]), prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=960)["query"]["pages"].values():
                if "imageinfo" not in p: print("no existe", p["title"]); continue
                ii = p["imageinfo"][0]; g = lambda k: re.sub("<[^>]+>", "", ii["extmetadata"].get(k, {}).get("value", "")).strip().replace(";", ",").replace("\n", " "); n = re.sub(r"[^\w.-]+", "_", p["title"][5:])
                if not n.lower().endswith(("jpg", "jpeg")): continue
                if not os.path.exists(D+n): open(D+n, "wb").write(pide(ii.get("thumburl") or ii["url"]))
                sal.write(";".join([p["title"], g("Artist"), g("LicenseShortName"), g("DateTimeOriginal"), ii["descriptionurl"]])+"\n"); print(n, "|", g("LicenseShortName"), ii["width"], ii["height"])
