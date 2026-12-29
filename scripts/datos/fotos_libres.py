"""Fotos de Wikimedia Commons con coordenadas, autor y licencia -> data/fotos_libres.csv. No descarga ninguna imagen.
Uso: python scripts/datos/fotos_libres.py"""
import csv, json, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
SITIOS = {"Alcañiz": (41.0510, -.1335, 3000), "La Estanca": (41.0660, -.1900, 3000), "Circuito": (41.0780, -.2040, 2500), "Valdealgorfa": (40.9905, -.0350, 3000), "Castelserás": (40.9800, -.1470, 3000), "Calanda": (40.9420, -.2320, 3000), "Alcorisa": (40.8920, -.3810, 3000), "Híjar": (41.1740, -.4480, 3000), "Caspe": (41.2330, -.0400, 3000), "Montoro y Órganos": (40.7180, -.5300, 5000), "Ejulve": (40.7780, -.5540, 5000), "Villarluengo": (40.6500, -.5280, 5000), "Cantavieja": (40.5260, -.4050, 4000), "Valmuel y Puigmoreno": (41.1080, -.2300, 5000), "Monroyo": (40.7870, -.0360, 3000), "Mas de las Matas": (40.8350, -.2430, 3000)}
def api(**q):
    r = urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(q, format="json")), headers={"User-Agent": "map-tools/1.0"})
    for i in range(6):
        time.sleep(4)
        try:
            d = json.load(urllib.request.urlopen(r, timeout=30))
            if "query" in d: break
            if "busy" not in str(d.get("error", {}).get("code")) or i == 5: break
            time.sleep(120)                          # buscador saturado: se espera, no se insiste
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == 5: raise
            time.sleep(max(30, int(e.headers.get("Retry-After") or 0)))      # se respeta la espera que pide el servidor
    if "query" not in d: raise SystemExit(f"Commons no responde como se espera: {d}")
    return d
def sitio(x):
    n, (la, lo, r) = x; F = []
    P = [str(g["pageid"]) for g in api(action="query", list="geosearch", gscoord=f"{la}|{lo}", gsradius=r, gsnamespace=6, gslimit=200)["query"]["geosearch"]]
    for i in range(0, len(P), 50):
        for p in api(action="query", pageids="|".join(P[i:i+50]), prop="imageinfo|coordinates", iiprop="extmetadata|size|url", iiextmetadatafilter="LicenseShortName|Artist|DateTimeOriginal", colimit=500)["query"]["pages"].values():
            if "imageinfo" not in p: continue
            i_ = p["imageinfo"][0]; m = i_["extmetadata"]; c = p.get("coordinates", [{}])[0]; v = lambda k: __import__("re").sub("<[^>]+>", "", m.get(k, {}).get("value", "")).strip()
            F.append([n, p["title"][5:], c.get("lat"), c.get("lon"), v("LicenseShortName"), v("Artist")[:80], v("DateTimeOriginal")[:19], f"{i_['width']}x{i_['height']}", i_["descriptionurl"]])
    return n, F
if __name__ == "__main__":
    C = "sitio titulo lat lon licencia autor fecha tamano pagina".split(); P = "data/fotos_libres.csv"
    V = {f["pagina"]: f for f in csv.DictReader(open(P, encoding="utf-8"))} if __import__("os").path.exists(P) else {}
    for x in SITIOS.items():                     # de uno en uno, y se guarda tras cada sitio: si se corta, no se repite
        if any(f["sitio"] == x[0] for f in V.values()): continue
        n, F = sitio(x); print(n, len(F), flush=True)
        for f in F: V.setdefault(f[-1], dict(zip(C, f)))
        with open(P, "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, C); w.writeheader(); w.writerows(sorted(V.values(), key=lambda r: (r["sitio"], r["titulo"])))
    print(len(V), "fotos distintas")
