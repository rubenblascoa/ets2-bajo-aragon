"""Medidas de los hitos con Catastro (planta y plantas) y MDT25 (altitud). -> data/hitos_medidas.json"""
import json, math, re, sys, zipfile
import numpy as np, tifffile
from scipy.spatial import ConvexHull
sys.path.insert(0, "scripts/datos")
from geo import utm, E0, N0
sys.stdout.reconfigure(encoding="utf-8")
H = [("Castillo de los Calatravos", 41.0484, -.1327, "44013"), ("Santa María la Mayor", 41.0514, -.1326, "44013"), ("Ayuntamiento de Alcañiz", 41.0505, -.1326, "44013"), ("Lonja", 41.0506, -.1324, "44013"),
     ("Iglesia de los Escolapios", 41.0502, -.1323, "44013"), ("Iglesia de San Francisco", 41.045, -.1306, "44013"), ("Santo Domingo", 41.0519, -.1382, "44013"), ("Ermita de Pueyos", 41.0662, -.148, "44013"),
     ("Hospital nuevo", 41.0596, -.1333, "44013"), ("Hospital Comarcal", 41.0451, -.1299, "44013"), ("Estación de autobuses", 41.0422, -.1279, "44013"), ("ITV", 41.0225, -.0973, "44013"), ("Centro comercial oeste", 41.0505, -.1562, "44013"),
     ("Boxes del circuito", 41.0782, -.199, "44013"), ("Torre del Campamento", 41.0359, -.1226, "44013"), ("Iglesia de Villarluengo", 40.6484, -.5302, "44274")]
with tifffile.TiffFile("data/grande/ign/mdt25.tif") as t:
    p = t.pages[0]; Z = p.asarray(); tp = p.tags["ModelTiepointTag"].value
def z(e, n): return round(float(Z[int((tp[4]-n)/25), int((e-tp[3])/25)]))
def rect(q):
    c = q[ConvexHull(q).vertices]; m = None
    for a, b in zip(c, np.roll(c, -1, 0)):
        d = (b-a)/np.hypot(*(b-a)); r = c @ np.array([[d[0], -d[1]], [d[1], d[0]]]); s = np.ptp(r, 0)
        if m is None or s[0]*s[1] < m[0]: m = (s[0]*s[1], max(s), min(s))
    return round(m[1], 1), round(m[2], 1)
def dentro(p, q):
    x, y = q.T; x2, y2 = np.roll(x, 1), np.roll(y, 1); c = (y > p[1]) != (y2 > p[1])
    return (c & (p[0] < (x2-x)*(p[1]-y)/np.where(y2 == y, 1e-9, y2-y)+x)).sum() % 2 == 1
def lee(m):
    zz = zipfile.ZipFile(f"data/grande/catastro/{m}.zip"); g = {n.split(".")[-2]: zz.read(n).decode("utf-8") for n in zz.namelist() if n.endswith(".gml")}
    B = {}
    for s in re.split(r"<gml:featureMember>", g["building"])[1:]:
        q = max((np.array(r.split(), float).reshape(-1, 2) for r in re.findall(r"<gml:posList[^>]*>([^<]+)", s)), key=len); a = re.search(r"beginning>(\d{4})", s)
        B[re.search(r"localId>([^<]+)", s).group(1)] = [q, a and a.group(1), re.findall(r"currentUse>([^<]+)", s)]
    P = {}
    for s in re.split(r"<gml:featureMember>", g["buildingpart"])[1:]:
        k = re.search(r"localId>([^<]+)_part", s); f = re.search(r"AboveGround>(\d+)<", s)
        if k and f: P[k.group(1)] = max(P.get(k.group(1), 0), int(f.group(1)))
    return B, P
D, out = {m: lee(m) for m in {h[3] for h in H}}, {}
for n, la, lo, m in H:
    e = np.array(utm(la, lo)); B, P = D[m]
    c = [k for k, v in B.items() if dentro(e, v[0])] or [min(B, key=lambda k: np.hypot(*(B[k][0]-e).T).min())]
    q, anyo, uso = B[c[0]]; L = rect(q); x, y = q.T; area = abs((x*np.roll(y, 1)-np.roll(x, 1)*y).sum())/2
    out[n] = {"lat": la, "lon": lo, "local_x": round(e[0]-E0), "local_y": round(e[1]-N0), "altitud": z(*e), "planta_m": L, "area_m2": round(area), "plantas_max": P.get(c[0]), "ref_catastral": c[0], "separacion_m": round(float(np.hypot(*(q-e).T).min()), 1)}
    print(n, {k: v for k, v in out[n].items() if k not in ("lat", "lon")})
json.dump(out, open("data/hitos_medidas.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n, la, lo in [("Puerto de Majalinos", 40.7519, -.5964), ("Mirador Órganos de Montoro", 40.6753, -.5489), ("Puerto de Villarluengo", 40.6602, -.5383), ("Villarluengo", 40.6484, -.5302), ("Mirador Valloré", 40.6934, -.6035), ("Montoro de Mezquita", 40.6912, -.5953), ("Ejulve", 40.7764, -.5519), ("Río Guadalope en Alcañiz", 41.0533, -.1261), ("La Estanca", 41.0625, -.195), ("Cabezo del Cuervo", 41.0416, -.1237)]:
    e = utm(la, lo); print(n, round(e[0]-E0), round(e[1]-N0), "alt", z(*e))
