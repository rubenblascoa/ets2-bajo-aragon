"""Error de posicion de los datos y de la conversion a metros. Uso: python scripts/datos/errores.py -> docs/errores.csv
A) 10 vertices geodesicos: nuestra conversion contra la UTM oficial del IGN.
B) edificios conocidos: OSM contra Catastro.  C) altitud: MDT25 contra la ortometrica de los vertices de A."""
import csv, json, math, re, sys, zipfile
import numpy as np, tifffile
from geo import utm, geodesica, ALCANIZ, E0, N0
sys.stdout.reconfigure(encoding="utf-8")
v = json.load(open("data/ign/vertices.json", encoding="utf-8"))
v = [x for x in v if x["huso"] == "30"]
v.sort(key=lambda x: math.hypot(float(x["x_etrs89"]) - E0, float(x["y_etrs89"]) - N0))
with tifffile.TiffFile("data/grande/ign/mdt25.tif") as t:
    p = t.pages[0]; Z = p.asarray(); sx, sy, _ = p.tags["ModelPixelScaleTag"].value; tp = p.tags["ModelTiepointTag"].value
    print("MDT25", Z.shape, "pixel", sx, sy, "origen", tp[3:5], "z", float(np.nanmin(Z)), float(np.nanmax(Z)))
def z(e, n):
    c, f = (e - tp[3]) / sx - .5, (tp[4] - n) / sy - .5; i, j = int(f), int(c); a, b = f - i, c - j
    return (Z[i, j]*(1-a)*(1-b) + Z[i, j+1]*(1-a)*b + Z[i+1, j]*a*(1-b) + Z[i+1, j+1]*a*b)
F = []
for x in v[:10]:
    e, n = utm(float(x["lat_etrs89"]), float(x["long_etrs89"])); X, Y = float(x["x_etrs89"]), float(x["y_etrs89"])
    F.append([x["nombre"], x["municipio"], X, Y, round(X - E0, 1), round(Y - N0, 1), round(math.hypot(e - X, n - Y), 4), float(x["alt_orto"]), round(float(z(X, Y)), 1)])
    print(F[-1])
with open("docs/errores.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow("vertice municipio utm_x utm_y local_x local_y error_conversion_m altitud_ign altitud_mdt25".split()); w.writerows(F)
print("max conversion", max(x[6] for x in F), "| MDT25-vertice media", np.mean([x[8]-x[7] for x in F]).round(1))
g = geodesica(ALCANIZ, (40.9434, -0.2320)); a, b = utm(*ALCANIZ), utm(40.9434, -0.2320); print("escala UTM en la zona", math.dist(a, b) / g)
# B: edificio de OSM (centro de la caja) contra el edificio de Catastro que lo contiene
bu = []
x = zipfile.ZipFile("data/grande/catastro/44013.zip"); s = x.read([n for n in x.namelist() if n.endswith("building.gml")][0]).decode("utf-8")
for m in re.finditer(r"<gml:lowerCorner>([\d.]+) ([\d.]+)</gml:lowerCorner>\s*<gml:upperCorner>([\d.]+) ([\d.]+)", s): bu.append(list(map(float, m.groups())))
bu = np.array(bu); print(len(bu), "edificios en Alcañiz")
for k in ("hitos", "servicios"):
    for o in json.load(open(f"data/osm/{k}.json", encoding="utf-8"))["elements"]:
        if o["type"] == "way" and "center" in o and o["tags"].get("building") and o["tags"].get("name") and 41.0 < o["center"]["lat"] < 41.12 and -0.26 < o["center"]["lon"] < -0.05:
            e, n = utm(o["center"]["lat"], o["center"]["lon"]); d = np.hypot((bu[:, 0]+bu[:, 2])/2 - e, (bu[:, 1]+bu[:, 3])/2 - n); i = d.argmin()
            print(o["tags"]["name"], round(d[i], 1), "m; caja catastro", (bu[i, 2]-bu[i, 0]).round(1), "x", (bu[i, 3]-bu[i, 1]).round(1))
