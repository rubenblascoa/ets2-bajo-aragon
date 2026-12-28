"""Calles de Alcañiz: lista, longitud y a que escala caben con edificios de tamaño real. -> docs/calles_alcaniz.csv"""
import csv, json, math, re, sys, zipfile
from collections import defaultdict
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, "scripts/datos"); sys.stdout.reconfigure(encoding="utf-8")
from geo import utm, E0, N0
TIPOS = {"trunk", "primary", "secondary", "tertiary", "residential", "living_street", "unclassified", "pedestrian"}
z = zipfile.ZipFile("data/grande/catastro/44013.zip"); s = z.read(next(n for n in z.namelist() if n.endswith("building.gml"))).decode("utf-8")
b = np.array([list(map(float, m)) for m in re.findall(r"<gml:lowerCorner>([\d.]+) ([\d.]+)</gml:lowerCorner>\s*<gml:upperCorner>([\d.]+) ([\d.]+)", s)])
c = (b[:, :2]+b[:, 2:])/2-[E0, N0]; arb = cKDTree(c)
largo, tipo, segs = defaultdict(float), {}, []
for w in json.load(open("data/osm/alcaniz_vias.json", encoding="utf-8"))["elements"]:
    t = w["tags"]
    if t.get("highway") not in TIPOS: continue
    p = np.array([np.subtract(utm(q["lat"], q["lon"]), (E0, N0)) for q in w["geometry"]])
    if len(p) < 2: continue
    l = np.hypot(*np.diff(p, axis=0).T); m = p.mean(0)
    if len(arb.query_ball_point(m, 80)) < 6 or np.hypot(*m) > 2600: continue        # solo casco: calle con edificios cerca
    n = t.get("name") or t.get("ref") or f"(sin nombre)"; largo[n] += l.sum(); tipo.setdefault(n, t["highway"])
    q = np.arange(0, l.sum(), 5.); a = np.r_[0, np.cumsum(l)]; xy = np.c_[np.interp(q, a, p[:, 0]), np.interp(q, a, p[:, 1])]
    d = np.gradient(xy, axis=0) if len(xy) > 1 else np.zeros_like(xy); segs.append(np.c_[xy, d, np.full(len(xy), w["id"])])
S = np.vstack(segs); km = sum(largo.values())/1000
print(len(largo)-1, "calles con nombre;", round(km, 1), "km;", "sin nombre", round(largo.get("(sin nombre)", 0)/1000, 1), "km; extension", np.percentile(S[:, 0], [1, 99]).round(), np.percentile(S[:, 1], [1, 99]).round())
r = np.hypot(S[:, 0], S[:, 1]); print("radio que contiene 80/90/95/99 % de calle:", np.percentile(r, [80, 90, 95, 99]).round())
for x in ("Andrade", "Aragón", "Mayor", "Bartolomé", "Galán"): print({k: (round(v), tipo[k]) for k, v in largo.items() if x in k})
# separacion con la calle paralela mas cercana
u = S[:, 2:4]/np.maximum(np.hypot(S[:, 2], S[:, 3]), 1e-9)[:, None]; T = cKDTree(S[:, :2]); sep = np.full(len(S), 999.)
for i, v in enumerate(T.query_ball_point(S[:, :2], 150)):
    v = np.array(v); v = v[S[v, 4] != S[i, 4]]; dd = S[v, :2]-S[i, :2]; lat = np.abs(dd @ [-u[i, 1], u[i, 0]]); lon = np.abs(dd @ u[i]); k = (np.abs(u[v] @ u[i]) > .9) & (lon < 6) & (lat > 8)
    if k.any(): sep[i] = lat[k].min()
print("separacion entre calles paralelas, mediana", np.median(sep[sep < 999]).round())
for e in (1, 1.5, 2, 2.5, 3, 3.5, 5): print(f"casco a 1:{e}: calle con menos de 22 m hasta la paralela: {100*(sep/e < 22).mean():.0f} %; radio del casco {np.percentile(r, 95)/e:.0f} m de juego; {km/e:.1f} km de calle")
with open("docs/calles_alcaniz.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["calle", "tipo_osm", "metros_reales"]); w.writerows(sorted(((k, tipo[k], round(v)) for k, v in largo.items()), key=lambda x: -x[2]))
json.dump([[[q["lat"], q["lon"]] for q in w["geometry"]] for w in json.load(open("data/osm/alcaniz_vias.json", encoding="utf-8"))["elements"] if w["id"] in set(S[:, 4].astype(np.int64))], open("data/calles_alcaniz.json", "w"))
