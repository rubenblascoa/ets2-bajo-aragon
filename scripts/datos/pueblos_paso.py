"""Pueblos por los que pasan nuestras carreteras y metros de travesia. -> docs/pueblos.csv
Cruza: hay edificios de Catastro a los dos lados o el centro esta a menos de 250 m. Junto: centro a menos de 1 km."""
import csv, glob, json, re, sys, zipfile
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, "scripts/datos"); sys.stdout.reconfigure(encoding="utf-8")
from geo import utm
bu = []
for f in glob.glob("data/grande/catastro/*.zip"):
    z = zipfile.ZipFile(f); s = z.read(next(n for n in z.namelist() if n.endswith("building.gml"))).decode("utf-8")
    bu += [((float(a)+float(c))/2, (float(b)+float(d))/2) for a, b, c, d in re.findall(r"<gml:lowerCorner>([\d.]+) ([\d.]+)</gml:lowerCorner>\s*<gml:upperCorner>([\d.]+) ([\d.]+)", s)]
B = cKDTree(bu); print(len(bu), "edificios")
O = json.load(open("data/tramos_reales.json", encoding="utf-8")); X, meta = [], []
for t in O:
    for l in t["lineas"]:
        p = np.array([utm(*q) for q in l]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.arange(0, s[-1], 20)
        X.append(np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])]); meta += [(t["version"], t["nombre"].split(":")[0])]*len(q)
X = np.vstack(X); K = cKDTree(X); F = []
for n in json.load(open("data/osm/nucleos.json", encoding="utf-8"))["elements"]:
    t = n["tags"]; e = np.array(utm(n["lat"], n["lon"])); d, i = K.query(e)
    if d > 1000 or not t.get("name") or t["name"] == "Alcañiz": continue
    c = X[K.query_ball_point(e, 1200)]; c = np.unique((c/20).round(), axis=0)*20; m = 20*sum(len(v) >= 3 for v in B.query_ball_point(c, 40)); cat = len(B.query_ball_point(e, 300)) > 5
    F.append([t["name"].split(" / ")[0], t["place"], t.get("population", ""), meta[i][0], meta[i][1], round(d), m if cat else "", "cruza" if d < 250 or m >= 300 else "junto", round(n["lat"], 4), round(n["lon"], 4)])
F.sort(key=lambda r: (r[3], r[4], r[0]))
with open("docs/pueblos.csv", "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow("pueblo tipo habitantes version carretera metros_al_centro metros_travesia relacion lat lon".split()); w.writerows(F)
for r in F: print(*r[:8], sep=" | ")
print(len(F), "nucleos;", sum(r[7] == "cruza" for r in F), "cruzados; travesia medida", sum(r[6] or 0 for r in F), "m")
