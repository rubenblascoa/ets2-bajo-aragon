"""Añade La Estanca (OpenStreetMap, ODbL) a data/osm/circuito.json. Uso: python scripts/circuito/datos_estanca.py consulta.json
La consulta es la de Overpass de los alrededores del embalse con 'out geom'. Solo se copian los elementos que usa el mod, y se crea el vial de entrada."""
import json, sys
import numpy as np
sys.path[:0] = ["scripts/circuito"]; import base as b
F = "data/osm/circuito.json"; D = json.load(open(F, encoding="utf-8")); ya = {x["id"] for x in D["elements"]}; n = 0
for x in json.load(open(sys.argv[1], encoding="utf-8"))["elements"]:
    if x["id"] == b.LAGO: x = dict(type="way", id=b.LAGO, tags=x["tags"], geometry=next(m["geometry"] for m in x["members"] if m["role"] == "outer"))      # solo el contorno de fuera
    if x["id"] in ya or not x.get("geometry"): continue
    t = x["tags"]; c = np.mean([b.ll(q) for q in x["geometry"]], 0)-b.T
    if t.get("highway") and x["id"] not in b.LAGO_VIAS: continue
    if not t.get("highway") and not (c[1] < 2330 and -7000 < c[0] < -3900): continue
    D["elements"].append(dict(type="way", id=x["id"], tags=t, geometry=x["geometry"])); ya.add(x["id"]); n += 1
# entrada: el final este de la carretera real no cabe (lo ocupa nuestra A-1408). Se baja por la pista de tierra que se ve en la ortofoto, desde la rotonda sur
V = {x["id"]: [b.ll(q)-b.T for q in x["geometry"]] for x in D["elements"] if x.get("geometry") and x["id"] in (b.ROT_SUR, 232367069)}; G = {x["id"]: x["geometry"] for x in D["elements"] if x["id"] in V}
pix = [(1122, 420), (1100, 478), (1092, 505), (1080, 540), (1065, 590), (1046, 628)]; u = np.array([(733900+(x/.3+2000)/2, 4552300-(y/.3+2900)/2) for x, y in pix]); r = (u-b._A[2])@np.linalg.inv(b._A[:2]); g = lambda q: dict(lat=round(b.LAT+q[1]/b.KN, 7), lon=round(b.LON+q[0]/b.KE, 7))
cerca = lambda i, p: G[i][int(np.hypot(*(np.array(V[i])-p).T).argmin())]
D["elements"] = [x for x in D["elements"] if x["id"] != b.ACCESO]+[dict(type="way", id=b.ACCESO, tags=dict(highway="unclassified", surface="unpaved", nota="sacado de la ortofoto, no de OSM"), geometry=[cerca(b.ROT_SUR, r[0]), *map(g, r), cerca(232367069, r[-1])])]
json.dump(D, open(F, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print("añadidos", n, "elementos;", len(D["elements"]), "en total; acceso", [q.round().tolist() for q in r])
