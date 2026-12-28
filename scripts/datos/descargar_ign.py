"""Hitos kilometricos y vertices geodesicos oficiales del IGN (CC BY 4.0) para comprobar posiciones.
Uso: python scripts/datos/descargar_ign.py"""
import json, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
def lee(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "map-tools/1.0"}), timeout=60).read()
W, S, E, N, C = -0.80, 40.45, 0.20, 41.30, 4
cajas = [(W + (E - W) * i / C, S + (N - S) * j / C, W + (E - W) * (i + 1) / C, S + (N - S) * (j + 1) / C) for i in range(C) for j in range(C)]
def hitos(b):
    r, k = [], 0
    while True:
        d = json.loads(lee("https://api-features.idee.es/collections/markerpost/items?f=json&limit=500&offset=%d&bbox=%s" % (k, ",".join(f"{v:.5f}" for v in b))))
        r += [(f["id"], f["properties"]["href_vial"].split("VIAL_")[-1], f["properties"]["numero"], *f["geometry"]["coordinates"]) for f in d["features"]]
        k += len(d["features"])
        if not d["features"] or k >= d["numberMatched"]: return r
with ThreadPoolExecutor(6) as p: h = sorted({x[0]: x for r in p.map(hitos, cajas) for x in r}.values())
json.dump(h, open("data/ign/hitos_km.json", "w"), indent=0)
x = lee("https://www.ign.es/wfs/redes-geodesicas?service=WFS&version=2.0.0&request=GetFeature&typeNames=RED_ROI").decode()
v = []
for m in re.findall(r"<wfs:member>(.*?)</wfs:member>", x, re.S):
    a = dict(re.findall(r"<redes-geodesicas:(\w+)>([^<]*)<", m)); la, lo = float(a["lat_etrs89"]), float(a["long_etrs89"])
    if S < la < N and W < lo < E: v.append(a)
json.dump(v, open("data/ign/vertices.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(h), "hitos;", len(v), "vertices"); print(v[:2])
