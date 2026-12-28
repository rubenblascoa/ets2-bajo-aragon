"""Dibuja docs/plano.png y docs/plano_alcaniz.png. Uso: python scripts/datos/plano.py <red del juego.csv>"""
import csv, json, sys
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib import patheffects as pe
sys.path.insert(0, "scripts/datos")
from tramos_geo import plano, juego
R = json.load(open("data/tramos.json", encoding="utf-8"))
g = np.array([[float(v) for v in r[1:5]] for r in csv.reader(open(sys.argv[1])) if not r[0].startswith("prefab")])
C = {"v0.1": ("#0072B2", "v0.1 red principal y seis salidas"), "v0.3": ("#D55E00", "v0.2 a v0.5 Alcañiz y alrededores"), "v0.4": ("#D55E00", None), "v0.6": ("#CC3399", "v0.6 Ruta del Silencio (A-1702)"), "v0.7": ("#2E8B57", "v0.7 carreteras entre pueblos")}
PB = {"Alcañiz": (41.051, -.1335), "Caspe": (41.233, -.0388), "Híjar": (41.1747, -.4516), "Calanda": (40.9405, -.2327), "Alcorisa": (40.8925, -.3815), "Andorra": (40.977, -.4466), "Gargallo": (40.8354, -.5815), "Ejulve": (40.7764, -.5519), "Villarluengo": (40.6484, -.5302), "Cantavieja": (40.5267, -.4052), "Castellote": (40.8005, -.3192), "Mas de las Matas": (40.836, -.2437), "Monroyo": (40.7885, -.0355), "Morella": (40.619, -.0995), "Valdealgorfa": (40.9908, -.0349), "Castelserás": (40.9815, -.1442), "Calaceite": (41.0163, .1886)}
ENL = [("1 Zaragoza", -50243, 45961, 1), ("2 Lleida", -46398, 46429, 0), ("3 Tarragona", -44570, 48636, 1), ("4 Costa (Vinaròs)", -47271, 51794, 0), ("5 Monreal / Teruel norte", -53417, 48598, 1), ("6 Teruel", -53035, 51331, 1)]
SERV = [("G", 41.0526, -.1528), ("T", 41.0522, -.142), ("D", 41.0177, -.0902), ("G", 40.9946, -.0327), ("G", 40.943, -.235), ("G", 40.89, -.375), ("G", 41.18, -.45), ("G", 41.23, -.045), ("D", 41.0819, -.2515), ("G", 40.833, -.24)]
DES = {"Castelserás": (-120, -90), "Valdealgorfa": (70, 170), "Calanda": (60, 130), "Alcorisa": (-450, 190), "Mas de las Matas": (70, 60), "Castellote": (-620, 130)}
halo = [pe.withStroke(linewidth=3, foreground="white")]
def base(ax, w):
    for x1, z1, x2, z2 in g: ax.plot([x1, x2], [z1, z2], c="#B8BDC4", lw=w, zorder=1)
    for r in sorted(R, key=lambda r: r["version"], reverse=True):
        for l in r["lineas"]: ax.plot(*np.array(l).T, c=C[r["version"]][0], lw=3 if r["version"] == "v0.1" else 2.2, solid_capstyle="round", zorder=3)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); [s.set_color("#CCC") for s in ax.spines.values()]
def servicios(ax, t):
    for k, la, lo in SERV: ax.scatter(*plano(la, lo), s=t, marker="s", c="#222", zorder=6); ax.text(*plano(la, lo), k, color="w", fontsize=t**.5*.55, ha="center", va="center", zorder=7, weight="bold")
fig, ax = plt.subplots(figsize=(15, 13)); base(ax, 1)
for n, p in PB.items(): q = plano(*p); ax.plot(*q, "o", c="#222", ms=5, zorder=5); ax.text(q[0]+DES.get(n, (60, -60))[0], q[1]+DES.get(n, (60, -60))[1], n, fontsize=17 if n == "Alcañiz" else 11, weight="bold" if n == "Alcañiz" else None, path_effects=halo, zorder=8)
for n, x, z, ok in ENL: ax.scatter(x, z, s=190, c="#F0E442" if ok else "white", edgecolors="#222", linewidths=2, zorder=9); ax.text(x, z-150, n, ha="center", fontsize=13, weight="bold", path_effects=halo, zorder=10)
servicios(ax, 110); a = np.array(juego(41.051, -.1335)); ax.add_patch(plt.Circle(a, 2400, fill=False, ls="--", ec="#888", lw=1.2, zorder=2))
for k, (c, t) in C.items():
    if t: km = sum(r["km_nuevos"] for r in R if (r["version"] in ("v0.3", "v0.4") if k == "v0.3" else r["version"] == k)); ax.plot([], [], c=c, lw=4, label=f"{t}: {km:.0f} km reales, {km/19.8648:.1f} de juego")
ax.plot([], [], c="#B8BDC4", lw=2, label="Carreteras que ya tiene ETS2"); ax.scatter([], [], s=120, c="#F0E442", edgecolors="#222", linewidths=2, label="Enlace con ramal de SCS disponible"); ax.scatter([], [], s=120, c="white", edgecolors="#222", linewidths=2, label="Enlace que necesita un cruce nuevo")
ax.scatter([], [], s=90, c="#222", marker="s", label="Servicios: G gasolinera, T taller, D descanso"); ax.plot([], [], ls="--", c="#888", label="Zona donde se ensancha Alcañiz")
ax.set_xlim(-54600, -43500); ax.set_ylim(52500, 45000); ax.plot([-44800, -43800], [52250]*2, c="#222", lw=3); ax.text(-44300, 52200, "1 km de juego = 19,9 km reales", ha="center", va="bottom", fontsize=10)
ax.legend(loc="upper center", bbox_to_anchor=(.5, -.01), ncol=2, fontsize=12, frameon=False); ax.set_title("Bajo Aragón en ETS2: trazado, versiones, enlaces y servicios", fontsize=18, loc="left", weight="bold"); plt.tight_layout(); plt.savefig("docs/plano.png", dpi=100, bbox_inches="tight")
fig, ax = plt.subplots(figsize=(12, 10)); base(ax, 1); ax.set_xlim(a[0]-1650, a[0]+1350); ax.set_ylim(a[1]+1300, a[1]-1300)
for l in json.load(open("data/calles_alcaniz.json")): ax.plot(*np.array([plano(*p) for p in l]).T, c="#7A6A5A", lw=1.1, zorder=2.5)
for n, la, lo in [("Castillo", 41.0484, -.1327), ("Santa María", 41.0514, -.1326), ("Puente", 41.0533, -.1261), ("La Estanca", 41.0625, -.195), ("Circuito", 41.0785, -.2005), ("Polígono La Estación", 41.0624, -.1526), ("Polígono Las Horcas", 41.0238, -.0995), ("Hospital nuevo", 41.0596, -.1333), ("Salada", 40.9918, -.2118), ("Castelserás", 40.9815, -.1442), ("Valdealgorfa", 40.9908, -.0349)]:
    q = plano(la, lo); ax.plot(*q, "o", c="#222", ms=7, zorder=6); ax.text(q[0]+14, q[1]+(28 if n in ("Castillo", "Puente", "Valdealgorfa") else -10), n, fontsize=12, path_effects=halo, zorder=8)
servicios(ax, 200); ax.plot([a[0]+1050, a[0]+1250], [a[1]+1230]*2, c="#222", lw=3); ax.text(a[0]+1150, a[1]+1215, "200 m de juego", ha="center", va="bottom")
ax.set_title("Alcañiz con todas sus calles, a 1:2, y alrededores", fontsize=16, loc="left", weight="bold"); plt.tight_layout(); plt.savefig("docs/plano_alcaniz.png", dpi=90, bbox_inches="tight")
