"""Tres esquemas de como queda el mod: general, Alcañiz y Ruta del Silencio.
Uso: python scripts/datos/esquemas.py <red del juego.csv> <carpeta de salida>"""
import csv, json, math, os, re, sys, zipfile
import numpy as np, tifffile, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib import patheffects as pe; from matplotlib.collections import PolyCollection
from scipy.spatial import cKDTree
sys.path.insert(0, "scripts/datos")
from tramos_geo import plano, juego
from geo import utm
RED, SAL = sys.argv[1:3]; os.makedirs(SAL, exist_ok=True)
plt.rcParams["font.family"] = "Segoe UI"
R = json.load(open("data/tramos.json", encoding="utf-8")); REAL = json.load(open("data/tramos_reales.json", encoding="utf-8")); PU = list(csv.DictReader(open("docs/pueblos.csv", encoding="utf-8")))
AGUA = json.load(open("data/osm/agua.json", encoding="utf-8"))["elements"]; A = np.array(juego(41.051, -.1335))
F, AZ, NA, MO, VE, AG = "#F6F3EC", "#1F6FB2", "#D9591C", "#B02E82", "#3B8A57", "#8CC4E0"
h = lambda w=3: [pe.withStroke(linewidth=w, foreground=F)]
def lienzo(w, a, t, sub):
    f, ax = plt.subplots(figsize=(w, a), facecolor=F); ax.set_facecolor(F); ax.set_aspect("equal"); ax.axis("off")
    f.text(.03, .965, t, fontsize=26, weight="bold", va="top"); f.text(.03, .925, sub, fontsize=13, color="#555", va="top"); return f, ax
def linea(ax, l, c, w, z=4, borde=True):
    l = np.array(l)
    if borde: ax.plot(*l.T, c="white", lw=w+2.5, zorder=z-.5, solid_capstyle="round")
    ax.plot(*l.T, c=c, lw=w, zorder=z, solid_capstyle="round")
def rot(ax, q, t, d=(0, 0), s=11, b=False, c="#222", **k): ax.annotate(t, q, xytext=d, textcoords="offset points", fontsize=s, weight="bold" if b else None, color=c, path_effects=h(), zorder=12, va="center", **k)
def une(g):
    """Encadena los trozos de orilla de un lago partido en varias lineas."""
    g = [[(p["lat"], p["lon"]) for p in l] for l in g]; o = []
    while g:
        c = g.pop(0); k = True
        while k and c[0] != c[-1]:
            k = False
            for i, l in enumerate(g):
                if l[0] == c[-1]: c += l[1:]
                elif l[-1] == c[-1]: c += l[::-1][1:]
                else: continue
                g.pop(i); k = True; break
        o.append([{"lat": a, "lon": b} for a, b in c])
    return o
def rios(ax, w):
    for x in AGUA:
        g = [x["geometry"]] if "geometry" in x else [m["geometry"] for m in x.get("members", []) if m.get("role") != "inner" and "geometry" in m]
        if "geometry" not in x: g = une(g)
        for l in g:
            q = np.array([plano(p["lat"], p["lon"]) for p in l if p])
            if x["tags"].get("waterway") == "river": ax.plot(*q.T, c=AG, lw=w, zorder=2, solid_capstyle="round")
            elif len(q) > 3: ax.fill(*q.T, c=AG, zorder=2)
COL = lambda v: {"v0.1": AZ, "v0.6": MO, "v0.7": VE}.get(v, NA)
# --- general
f, ax = lienzo(17, 14, "Bajo Aragón en ETS2: esquema general", "Carreteras, pueblos de paso y las seis entradas desde el mapa del juego. Es un plano, no una captura.")
for r in csv.reader(open(RED)):
    if not r[0].startswith("prefab"): ax.plot([float(r[1]), float(r[3])], [float(r[2]), float(r[4])], c="#C9C5BB", lw=1.2, zorder=1)
rios(ax, 1.2)
for r in sorted(R, key=lambda r: r["version"], reverse=True):
    for l in r["lineas"]: linea(ax, l, COL(r["version"]), 3.6 if r["version"] == "v0.1" else 2.6)
G = {"Calanda": (8, 10), "Caspe": (0, 13), "Híjar": (-40, 4), "Alcorisa": (-30, -14), "Andorra": (-54, 0), "Monroyo": (9, 4), "Morella": (9, 6), "Cantavieja": (8, 10), "Castellote": (-66, -2), "Villarluengo": (-80, 0), "Ejulve": (-46, 0), "Gargallo": (-44, 12), "Mas de las Matas": (8, 9), "Valdealgorfa": (10, -10), "Castelserás": (-34, -14), "Montalbán": (0, 13), "Calaceite": (0, 13), "Gandesa": (0, 13), "Mequinenza": (0, 13), "Quinto": (9, 0), "Azaila": (9, 0), "Traiguera": (0, 13), "Albalate del Arzobispo": (-128, 0), "Cedrillas": (0, 13), "Allepuz": (0, -13), "Móra d'Ebre": (0, 13), "Aguaviva": (4, -13), "Belmonte de San José": (9, 6), "Falset": (0, -13), "Fortanete": (0, -13)}
for x in PU:
    if x["tipo"] == "hamlet": continue
    q = plano(float(x["lat"]), float(x["lon"])); ax.scatter(*q, s=34 if x["pueblo"] in G else 16, c="#222", zorder=10, edgecolors="white")
    if x["pueblo"] in G: rot(ax, q, x["pueblo"], G[x["pueblo"]], 11.5)
for l in json.load(open("data/calles_alcaniz.json")): ax.plot(*np.array([plano(*p) for p in l]).T, c="#8A7966", lw=.6, zorder=3)
rot(ax, plano(41.0505, -.1326), "ALCAÑIZ", (14, 24), 21, True)
for n, x, z, d in [("1  Zaragoza", -50243, 45961, (-86, 12)), ("2  Lleida", -46398, 46402, (12, 14)), ("3  Tarragona", -44570, 48636, (-30, 20)), ("4  Costa (Vinaròs)", -47271, 51794, (-40, -22)), ("5  Monreal", -53417, 48598, (-40, 20)), ("6  Teruel", -53035, 51331, (-40, -22))]:
    ax.scatter(x, z, s=230, c="#F2C230", edgecolors="#222", linewidths=1.8, zorder=11); rot(ax, (x, z), n, d, 14, True)
for c, t in [(AZ, "Carreteras principales y seis entradas"), (NA, "Alcañiz y alrededores"), (MO, "Ruta del Silencio"), (VE, "Carreteras entre pueblos"), ("#C9C5BB", "Lo que ya trae el juego")]: ax.plot([], [], c=c, lw=5, label=t)
ax.set_xlim(-54300, -43900); ax.set_ylim(52350, 45250); ax.legend(loc="lower right", fontsize=13, frameon=False); f.subplots_adjust(.01, .01, .99, .91); f.savefig(f"{SAL}/01 - General.png", dpi=110, facecolor=F); plt.close(f)
# --- Alcañiz
f, ax = lienzo(16, 14.5, "Alcañiz: todas las calles, a 1:2", "179 calles con nombre, con sus edificios de Catastro. En el juego, edificios y anchos de calle a tamaño real.")
L = json.load(open("data/calles_alcaniz.json")); P = np.array([p for l in L for p in l]); U = np.array([utm(*p) for p in P]); m = U.mean(0); d = (U-m)/1000
base = lambda d: np.c_[np.ones(len(d)), d, d**2, d[:, 0]*d[:, 1]]; K = np.linalg.lstsq(base(d), P, rcond=None)[0]; T = cKDTree(U)
z = zipfile.ZipFile("data/grande/catastro/44013.zip"); s = z.read(next(n for n in z.namelist() if n.endswith("building.gml"))).decode("utf-8"); pol = []
for q in re.findall(r"<gml:exterior>.*?<gml:posList[^>]*>([^<]+)", s, re.S):
    q = np.array(q.split(), float).reshape(-1, 2)
    if T.query(q.mean(0))[0] < 90: pol.append(np.array([plano(*p) for p in base((q-m)/1000) @ K]))
ax.add_collection(PolyCollection(pol, facecolors="#D8C3A5", edgecolors="#B59E7C", linewidths=.3, zorder=3)); rios(ax, 9)
for l in L: linea(ax, [plano(*p) for p in l], "#6B6258", 1.3, 3.8, False)
for r in R:
    for l in r["lineas"]: linea(ax, l, AZ if r["version"] == "v0.1" else NA if r["version"] in ("v0.3", "v0.4") else VE, 4 if r["version"] == "v0.1" else 3)
OV = json.load(open("data/osm/alcaniz_vias.json", encoding="utf-8"))["elements"]; hechas = set()
for n in ["Avenida Aragón", "Calle Mayor", "Paseo de Andrade", "Avenida Bartolomé Esteban", "Avenida Galán Bergua", "Avenida Maestrazgo", "Calle Blasco"]:
    g = [np.array([plano(p["lat"], p["lon"]) for p in x["geometry"]]) for x in OV if x["tags"].get("name") == n and x["tags"].get("highway") != "service"]
    if not g: print("sin calle", n); continue
    c = np.vstack(g); w = min(g, key=lambda a: np.hypot(*(a.mean(0)-c.mean(0)))); d_ = w[-1]-w[0]; an = -math.degrees(math.atan2(d_[1], d_[0])); an = (an+90) % 180-90
    ax.text(*w.mean(0), n, rotation=an, fontsize=9.5, weight="bold", color="#3A2E20", ha="center", va="center", path_effects=[pe.withStroke(linewidth=3, foreground="white")], zorder=12)
for n, la, lo, k in [("Castillo", 41.0484, -.1327, (-150, -12)), ("Santa María y plaza de España", 41.0512, -.1326, (-262, 2)), ("Puente del Guadalope", 41.0533, -.1261, (90, 14)), ("La Estanca", 41.0625, -.195, (-100, 18)), ("Circuito", 41.0785, -.2005, (14, 10)), ("Polígono La Estación", 41.0624, -.1526, (30, 10)), ("Hospital nuevo", 41.0596, -.1333, (14, 10)), ("Ermita de Pueyos", 41.0662, -.148, (14, 6)), ("Polígono Las Horcas", 41.0238, -.0995, (-10, 20)), ("Cabezo del Cuervo", 41.0416, -.1237, (60, -26))]:
    q = plano(la, lo); ax.scatter(*q, s=95, c="#C62828", edgecolors="white", linewidths=1.5, zorder=11); ax.annotate(n, q, xytext=k, textcoords="offset points", fontsize=13, weight="bold", path_effects=h(), zorder=12, va="center", arrowprops=dict(arrowstyle="-", color="#999", lw=1) if abs(k[0]) > 50 else None)
for n, x, zz in [("a Zaragoza", -1140, -770), ("a Caspe y Lleida", 380, -930), ("a Calanda y Teruel", -1090, 640), ("a Castelserás", -480, 880), ("a Valdealgorfa y la costa", 480, 1000)]: ax.text(A[0]+x, A[1]+zz, n, fontsize=13, color=AZ, weight="bold", path_effects=h(4), zorder=13)
ax.plot([A[0]-20, A[0]+180], [A[1]-900]*2, c="#222", lw=4); ax.text(A[0]+80, A[1]-915, "200 m de juego", ha="center", va="bottom", fontsize=11)
ax.set_xlim(A[0]-1150, A[0]+1100); ax.set_ylim(A[1]+1020, A[1]-960); f.subplots_adjust(.01, .01, .99, .91); f.savefig(f"{SAL}/02 - Alcañiz.png", dpi=110, facecolor=F); plt.close(f)
# --- Ruta del Silencio
f, ax = lienzo(15, 15, "Ruta del Silencio (A-1702)", "De Gargallo a Cantavieja: 68 km reales, 55,6 de ellos por la A-1702 (2,8 km de juego). Arriba el trazado; abajo, la altitud real."); ax.set_position([.02, .27, .96, .64]); rios(ax, 2.5)
for r in R:
    for l in r["lineas"]: linea(ax, l, MO if r["version"] == "v0.6" else AZ if r["version"] == "v0.1" else VE, 6 if r["version"] == "v0.6" else 3, 5 if r["version"] == "v0.6" else 4)
H = [("Gargallo", 40.8354, -.5815, (-70, 12), 1), ("Ejulve", 40.7764, -.5519, (16, 0), 1), ("Puerto de Majalinos (1.456 m), desvío por la A-2403", 40.7519, -.5964, (-375, 0), 0), ("Mirador y monumento", 40.7309, -.534, (16, 0), 0), ("Miradores de los Órganos de Montoro", 40.6753, -.5489, (24, -4), 0), ("Cortados de Valloré, fuera de la A-1702", 40.6934, -.6035, (-300, 0), 0), ("Puerto de Villarluengo (1.130 m)", 40.6602, -.5383, (24, -12), 0), ("Villarluengo", 40.6484, -.5302, (24, -20), 1), ("Cañada de Benatanduz", None, None, (-175, 0), 1), ("Cantavieja", 40.5267, -.4052, (14, 14), 1)]
for i, (n, la, lo, k, pueblo) in enumerate(H):
    if la is None: x = next(x for x in PU if x["pueblo"] == n); la, lo = float(x["lat"]), float(x["lon"]); H[i] = (n, la, lo, k, pueblo)
    q = plano(la, lo); ax.scatter(*q, s=120, c="#222" if pueblo else "#C62828", marker="o" if pueblo else "^", edgecolors="white", linewidths=1.5, zorder=11); rot(ax, q, n, k, 14, bool(pueblo))
q = np.vstack([l for r in R if r["version"] == "v0.6" for l in r["lineas"]]); cx = (q[:, 0].min()+q[:, 0].max())/2; ax.set_xlim(cx-1150, cx+1150); ax.set_ylim(q[:, 1].max()+130, q[:, 1].min()-130)
with tifffile.TiffFile("data/grande/ign/mdt25.tif") as t: Z = t.pages[0].asarray(); tp = t.pages[0].tags["ModelTiepointTag"].value
l = np.array([p for r in REAL if r["nombre"].startswith("A-1702") for l in r["lineas"] for p in l]); e = np.array([utm(*p) for p in l]); km = np.r_[0, np.cumsum(np.hypot(*np.diff(e, axis=0).T))]/1000; v = np.arange(0, km[-1], .1); alt = Z[((tp[4]-np.interp(v, km, e[:, 1]))/25).astype(int), ((np.interp(v, km, e[:, 0])-tp[3])/25).astype(int)]
a2 = f.add_axes([.07, .05, .89, .17], facecolor=F); a2.fill_between(v, alt, 800, color=MO, alpha=.22); a2.plot(v, alt, c=MO, lw=2.5); a2.set_ylim(800, 1750); a2.set_xlim(0, v[-1]); a2.set_xlabel("km reales desde Gargallo", fontsize=12); a2.set_ylabel("metros", fontsize=12); [a2.spines[k].set_visible(False) for k in ("top", "right")]
for n, la, lo, _, _ in H:
    u = np.array(utm(la, lo)); d = np.hypot(*(e-u).T); i = d.argmin()
    if d[i] < 700 and "Villarluengo (" not in n: y = float(np.interp(km[i], v, alt)); a2.plot([km[i]]*2, [y, y+60], c="#777", lw=1); a2.text(km[i], y+70, n.split(" (")[0].replace("Miradores de los ", "").replace("Puerto de ", ""), fontsize=10.5, ha="left" if km[i] < 2 else "right" if km[i] > v[-1]-3 else "center")
f.savefig(f"{SAL}/03 - Ruta del Silencio.png", dpi=110, facecolor=F); print("km perfil", v[-1], "alt", alt.min(), alt.max(), len(pol), "edificios")
