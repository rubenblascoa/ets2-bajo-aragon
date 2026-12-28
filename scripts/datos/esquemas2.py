"""Esquemas 4 a 15. Uso: python scripts/datos/esquemas2.py <red del juego.csv> <carpeta> [numeros...]"""
import csv, json, math, os, re, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np, tifffile, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib import patheffects as pe; from matplotlib.collections import PolyCollection, LineCollection; from matplotlib.colors import LightSource; from matplotlib.patches import FancyBboxPatch
from scipy.spatial import cKDTree
sys.path.insert(0, "scripts/datos")
from tramos_geo import plano, juego
from geo import utm
plt.rcParams["font.family"] = "Segoe UI"
RED, SAL = sys.argv[1:3]
F, AZ, NA, MO, VE, AG, RO = "#F6F3EC", "#1F6FB2", "#D9591C", "#B02E82", "#3B8A57", "#8CC4E0", "#C62828"
COL = {"v0.1": AZ, "v0.3": NA, "v0.4": NA, "v0.6": MO, "v0.7": VE}
J = lambda p: json.load(open(p, encoding="utf-8"))
h = lambda w=3, c=F: [pe.withStroke(linewidth=w, foreground=c)]
PU = list(csv.DictReader(open("docs/pueblos.csv", encoding="utf-8"))); LL = {x["pueblo"]: (float(x["lat"]), float(x["lon"])) for x in PU}; LL["Alcañiz"] = (41.0505, -.1326)
RAD = [("N-232 km 169,8", 41.21121, -.46718, 90), ("N-232 km 137,8", 41.0518, -.17622, 90), ("N-232 km 129", 41.01965, -.09445, 90), ("N-211 km 228,2", 40.95325, -.22787, 90), ("N-420 km 777", 41.01711, .1993, 80)]
def hoja(w, a, t, sub, filas=1, cols=1, **k):
    f, ax = plt.subplots(filas, cols, figsize=(w, a), facecolor=F, squeeze=False, **k)
    f.text(.03, 1-.45/a, t, fontsize=26, weight="bold", va="top"); f.text(.03, 1-1.05/a, sub, fontsize=13, color="#555", va="top")
    f.subplots_adjust(.03, .03, .97, 1-1.6/a, .06, .14)
    for x in ax.flat: x.set_facecolor(F)
    return f, ax
def limpio(x): x.set_aspect("equal"); x.set_xticks([]); x.set_yticks([]); [s.set_color("#D5D0C4") for s in x.spines.values()]
def fin(f, n, t): f.savefig(f"{SAL}/{n} - {t}.png", dpi=105, facecolor=F); plt.close(f); return f"{n} {t}"
def linea(x, l, c, w, z=4): l = np.asarray(l); x.plot(*l.T, c="white", lw=w+2, zorder=z-.5, solid_capstyle="round"); x.plot(*l.T, c=c, lw=w, zorder=z, solid_capstyle="round")
def rotulo(x, q, t, d=(7, 5), s=10, **k): x.annotate(t, q, xytext=d, textcoords="offset points", fontsize=s, path_effects=h(), zorder=12, va="center", **k)
def scs(x, c="#C9C5BB", w=1.2): x.add_collection(LineCollection([[(float(r[1]), float(r[2])), (float(r[3]), float(r[4]))] for r in csv.reader(open(RED)) if not r[0].startswith("prefab")], colors=c, linewidths=w, zorder=1))
def catastro(m):
    z = zipfile.ZipFile(f"data/grande/catastro/{m}.zip"); g = {n.split(".")[-2]: z.read(n).decode("utf-8") for n in z.namelist() if n.endswith(".gml")}; P, o = {}, []
    for s in g["buildingpart"].split("<gml:featureMember>")[1:]:
        k = re.search(r"localId>([^<]+)_part", s); a = re.search(r"AboveGround>(\d+)<", s)
        if k and a: P[k.group(1)] = max(P.get(k.group(1), 0), int(a.group(1)))
    for s in g["building"].split("<gml:featureMember>")[1:]:
        k = re.search(r"localId>([^<]+)", s).group(1)
        o += [(np.array(q.split(), float).reshape(-1, 2), P.get(k, 0)) for q in re.findall(r"<gml:exterior>.*?<gml:posList[^>]*>([^<]+)", s, re.S)]
    return o
def reales(): return [(t["version"], t["nombre"], np.array([utm(*p) for p in l])) for t in J("data/tramos_reales.json") for l in t["lineas"]]
def e4():
    f, ax = hoja(17, 12.5, "Qué se añade en cada versión", "En color, lo nuevo de cada versión. En gris oscuro, lo que ya estaba hecho.", 2, 3); R = J("data/tramos.json"); C = J("data/calles_alcaniz.json")
    P = [("v0.1  Red principal", ["v0.1"], "Seis carreteras y seis entradas\n608 km reales"), ("v0.2  Muestra", ["m"], "N-232a hasta el centro, con calidad final\nSe mide el rendimiento"), ("v0.3 a v0.5  Alcañiz", ["v0.3", "v0.4", "c"], "Todas las calles, hitos y alrededores\n70 km reales"), ("v0.6  Ruta del Silencio", ["v0.6"], "A-1702 y desvío a Majalinos\n63 km reales"), ("v0.7  Pueblos", ["v0.7", "p"], "Carreteras entre pueblos y los\npueblos de paso, 185 km reales"), ("v0.8 a v1.0  Remate", [], "Mapa y GPS, tráfico, pulido y entrega")]
    hecho = []
    for x, (t, v, d) in zip(ax.flat, P):
        limpio(x); scs(x, w=.7); x.set_xlim(-54000, -44000); x.set_ylim(52300, 45400)
        for r in R:
            for l in r["lineas"]:
                if r["version"] in v: linea(x, l, COL[r["version"]], 2.8, 6)
                elif r["version"] in hecho: x.plot(*np.array(l).T, c="#77716A", lw=1.7, zorder=4)
        if "c" in v or "c" in hecho: x.add_collection(LineCollection([[plano(*p) for p in l] for l in C], colors=NA if "c" in v else "#77716A", linewidths=.6, zorder=5))
        if "m" in v:
            l = np.array(next(r for r in R if "N-232a" in r["nombre"])["lineas"][0]); linea(x, l, NA, 4, 8)
        if "p" in v or "p" in hecho: x.scatter(*np.array([plano(float(p["lat"]), float(p["lon"])) for p in PU if p["relacion"] == "cruza" and p["tipo"] != "hamlet"]).T, s=20, c=VE if "p" in v else "#444", edgecolors="white", zorder=9)
        x.set_title(t, fontsize=16, weight="bold", loc="left"); x.text(.02, .03, d, transform=x.transAxes, fontsize=11.5, path_effects=h(4), zorder=20); hecho += v
    return fin(f, "04", "Versiones")
def centro(n, t, sub, caja, alt, nom, w=17, a=17):
    f, ax = hoja(w, a, t, sub); x = ax[0, 0]; limpio(x); e0 = np.array(utm(*LL["Alcañiz"])); B = [(q-e0, p) for q, p in catastro("44013") if np.abs(q.mean(0)-e0-[(caja[0]+caja[1])/2, (caja[2]+caja[3])/2]).max() < 2600]
    pal = ["#BDB7AA", "#F3E3B3", "#F2C879", "#EB9E54", "#D96C3F", "#B03A48", "#6A1B4D"]
    x.add_collection(PolyCollection([q for q, _ in B], facecolors=[pal[min(p, 6)] for _, p in B] if alt else "#D8C3A5", edgecolors="#8F7D63", linewidths=.35, zorder=3))
    for o in J("data/osm/agua.json")["elements"]:
        if o["tags"].get("waterway") == "river" and "Guadalope" in o["tags"].get("name", ""): x.plot(*(np.array([utm(p["lat"], p["lon"]) for p in o["geometry"]])-e0).T, c=AG, lw=13, zorder=2, solid_capstyle="round")
    G = {}
    for o in J("data/osm/alcaniz_vias.json")["elements"]:
        k = o["tags"].get("highway")
        if k in ("trunk", "primary", "secondary", "tertiary", "residential", "living_street", "unclassified", "pedestrian"):
            l = np.array([utm(p["lat"], p["lon"]) for p in o["geometry"]])-e0; x.plot(*l.T, c=NA if k in ("secondary", "tertiary") else AZ if k in ("trunk", "primary") else "#5D554B", lw=3 if k in ("secondary", "tertiary", "trunk", "primary") else 1.3, zorder=4, alpha=.9); G.setdefault(o["tags"].get("name"), []).append(l)
    usados = []
    for k, g in sorted(G.items(), key=lambda i: -sum(np.hypot(*np.diff(l, axis=0).T).sum() for l in i[1])):
        l = max(g, key=lambda l: np.hypot(*np.diff(l, axis=0).T).sum()); q = l[len(l)//2] if len(l) > 2 else l.mean(0)
        if not k or not nom or not (caja[0] < q[0] < caja[1] and caja[2] < q[1] < caja[3]) or any(np.hypot(*(q-u)) < nom for u in usados): continue
        usados.append(q); d = l[-1]-l[0]; an = (math.degrees(math.atan2(d[1], d[0]))+90) % 180-90
        x.text(*q, k.replace("Calle ", "C. ").replace("Avenida ", "Av. "), rotation=an, fontsize=7.8, ha="center", va="center", path_effects=[pe.withStroke(linewidth=2.5, foreground="white")], zorder=11)
    for k, la, lo, d in [("Castillo", 41.0484, -.1327, (-60, 0)), ("Santa María", 41.0514, -.1326, (10, 12)), ("Plaza de España", 41.0505, -.1326, (-112, -8)), ("Puente", 41.0533, -.1261, (12, 8)), ("San Francisco", 41.045, -.1306, (12, -10)), ("Santo Domingo", 41.0519, -.1382, (-102, 8)), ("Hospital Comarcal", 41.0451, -.1299, (14, 10)), ("Hospital nuevo", 41.0596, -.1333, (12, 0)), ("Estación de autobuses", 41.0422, -.1279, (12, 0))]:
        q = np.array(utm(la, lo))-e0
        if caja[0] < q[0] < caja[1] and caja[2] < q[1] < caja[3]: x.scatter(*q, s=90, c=RO, edgecolors="white", zorder=13); rotulo(x, q, k, d, 13, weight="bold")
    x.set_xlim(*caja[:2]); x.set_ylim(*caja[2:]); m = (caja[1]-caja[0]); x.plot([caja[0]+.03*m, caja[0]+.03*m+200], [caja[2]+.03*m]*2, c="#222", lw=4, zorder=20); x.text(caja[0]+.03*m+100, caja[2]+.038*m, "200 m reales", ha="center", fontsize=12, zorder=20, path_effects=h(4))
    if alt:
        for i, k in enumerate(["sin dato", "1 planta", "2", "3", "4", "5", "6 o más"]): x.scatter([], [], marker="s", s=170, c=pal[i], edgecolors="#8F7D63", label=k)
        x.legend(loc="lower right", fontsize=13, title="Plantas según Catastro", title_fontsize=13, facecolor=F, framealpha=1)
    return fin(f, n, t.split(":")[0])
def e5(): return centro("05", "Centro de Alcañiz: calles e hitos", "Plano real con edificios de Catastro y nombres de OSM. No caben todos los nombres: la lista completa está en docs/calles_alcaniz.csv.", (-560, 760, -660, 660), False, 52)
def e6(): return centro("06", "Alturas en Alcañiz: plantas de cada edificio", "Sirve para dar a cada casa su altura. La altura exacta en metros saldrá del LiDAR.", (-1100, 900, -1100, 900), True, 0)
def e7():
    f, ax = hoja(17, 13, "Alrededores de Alcañiz", "La Estanca, circuito, polígonos, ermita, saladas y accesos. Plano real sobre el relieve del IGN."); x = ax[0, 0]; limpio(x); e0 = np.array(utm(*LL["Alcañiz"])); relieve(x, e0, 1)
    B = [q-e0 for q, _ in catastro("44013")]; x.add_collection(PolyCollection(B, facecolors="#8C6D46", edgecolors="none", zorder=3))
    for o in J("data/osm/agua.json")["elements"]:
        g = [o["geometry"]] if "geometry" in o else [m["geometry"] for m in o.get("members", []) if m.get("role") != "inner" and "geometry" in m]
        for l in g:
            l = np.array([utm(p["lat"], p["lon"]) for p in l if p])-e0
            if o["tags"].get("waterway"): x.plot(*l.T, c="#4F9CC7", lw=3, zorder=2.5)
            elif len(l) > 3: x.fill(*l.T, c="#4F9CC7", zorder=2.5)
    for v, n, l in reales(): linea(x, l-e0, COL[v], 3.4 if v == "v0.1" else 2.6, 5)
    for k, la, lo, d in [("La Estanca", 41.0625, -.195, (12, 0)), ("Circuito", 41.0785, -.2005, (-66, 14)), ("Polígono La Estación", 41.0624, -.1526, (12, 10)), ("Polígono Las Horcas", 41.0238, -.0995, (12, 10)), ("Ermita de Pueyos", 41.0662, -.148, (12, 8)), ("Salada", 40.9918, -.2118, (12, 0)), ("El Palao", 41.0256, -.1835, (12, 0)), ("Cabezo del Cuervo", 41.0416, -.1237, (12, -4)), ("Monumento al tambor", 41.0588, -.1952, (-160, -8)), ("Castillo", 41.0484, -.1327, (-68, 0)), ("Parque tecnológico", 41.0812, -.1933, (12, 8))]: q = np.array(utm(la, lo))-e0; x.scatter(*q, s=110, c=RO, edgecolors="white", zorder=13); rotulo(x, q, k, d, 13, weight="bold")
    for k in ("Castelserás", "Valmuel", "Puigmoreno", "Valdealgorfa"): q = np.array(utm(*LL[k]))-e0; x.scatter(*q, s=60, c="#222", edgecolors="white", zorder=13); rotulo(x, q, k, (10, 0), 13)
    x.set_xlim(-11200, 10800); x.set_ylim(-8000, 7000); x.plot([-10700, -8700], [-7500]*2, c="#222", lw=4, zorder=20); x.text(-9700, -7350, "2 km reales", ha="center", fontsize=12, path_effects=h(4), zorder=20)
    return fin(f, "07", "Alrededores de Alcañiz")
def relieve(x, e0, paso):
    with tifffile.TiffFile("data/grande/ign/mdt25.tif") as t: Z = t.pages[0].asarray()[::paso, ::paso].astype(float)
    im = LightSource(315, 45).shade(Z, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("r", ["#C9D8B0", "#EFE6C2", "#D9BC8A", "#A98760", "#F4F1EC"]), vmin=100, vmax=1800, vert_exag=2.5, dx=25*paso, dy=25*paso, blend_mode="soft")
    x.imshow(im, extent=(700000-e0[0], 765000-e0[0], 4485000-e0[1], 4570000-e0[1]), zorder=0, interpolation="bilinear")
def e8():
    f, ax = hoja(17, 12.5, "Las seis entradas", "En gris, lo que trae el juego (discontinuo: carretera que no sale en su mapa). En azul, lo nuestro, con la unión final aún sin suavizar. Cuadros de 1.200 m de juego.", 2, 3)
    g = [r for r in csv.reader(open(RED)) if not r[0].startswith("prefab")]; R = J("data/tramos.json")
    for x, (t, d, X, Z, c) in zip(ax.flat, [("1  Zaragoza  (N-232)", "Hecha y conducida", -50243, 45961, VE), ("2  Lleida  (N-211)", "Falta un cruce nuevo en la autopista", -46398, 46402, RO), ("3  Tarragona  (N-420)", "Ramal aprovechable", -44570, 48636, "#E0A100"), ("4  Costa  (N-232)", "Falta un cruce nuevo: el ramal está suelto", -47271, 51794, RO), ("5  Monreal  (N-211)", "Ramal aprovechable", -53417, 48598, "#E0A100"), ("6  Teruel  (A-226)", "Ramal aprovechable", -53035, 51331, "#E0A100")]):
        limpio(x); [x.plot([float(r[1]), float(r[3])], [float(r[2]), float(r[4])], c="#8D887E", lw=3, ls="-" if r[5] == "True" else (0, (2, 1)), zorder=2) for r in g if abs(float(r[1])-X) < 1100 and abs(float(r[2])-Z) < 1100]
        for r in R:
            for l in r["lineas"]: linea(x, l, COL[r["version"]], 4.5, 5)
        x.scatter(X, Z, s=260, c=c, edgecolors="#222", linewidths=1.8, zorder=10); x.set_xlim(X-600, X+600); x.set_ylim(Z+600, Z-600); x.set_title(t, fontsize=16, weight="bold", loc="left"); x.text(.03, .04, f"{d}\nx {X}, z {Z}", transform=x.transAxes, fontsize=12.5, path_effects=h(4), zorder=20)
    return fin(f, "08", "Las seis entradas")
def pueblos(n, t, L, filas, cols, lado):
    f, ax = hoja(17, 4.25*filas+1.6, t, f"Planos reales con los edificios de Catastro. En color, la carretera del mod. Cuadros de {lado*2} m reales.", filas, cols); R = reales(); D = {}
    for x, (p, m) in zip(ax.flat, L):
        limpio(x); D[m] = D.get(m) or catastro(m); e = np.array(utm(*LL[p]))
        x.add_collection(PolyCollection([q for q, _ in D[m] if np.abs(q.mean(0)-e).max() < lado*1.2], facecolors="#D8C3A5", edgecolors="#A58F6E", linewidths=.4, zorder=3))
        for v, _, l in R:
            if np.abs(l-e).max(1).min() < lado*1.5: linea(x, l, COL[v], 3.2, 5)
        x.set_xlim(e[0]-lado, e[0]+lado); x.set_ylim(e[1]-lado, e[1]+lado); w = next(q for q in PU if q["pueblo"] == p); x.set_title(p, fontsize=14, weight="bold", loc="left"); x.set_title(f"{w['habitantes']} hab.", fontsize=11, loc="right", color="#666")
    for x in list(ax.flat)[len(L):]: x.axis("off")
    return fin(f, n, t)
def e9(): return pueblos("09", "Pueblos grandes de paso", [("Calanda", "44051"), ("Alcorisa", "44014"), ("Mas de las Matas", "44149" if os.path.exists("data/grande/catastro/44149.zip") else MM), ("Híjar", "44128"), ("Andorra", "44025"), ("Caspe", "50074"), ("Castelserás", "44068"), ("Valdealgorfa", "44254")], 2, 4, 700)
MM = "44152"
def e10():
    N = {}
    for a in json.load(open("data/municipios.json", encoding="utf-8")).items(): N[a[1]] = a[0]
    L = [(p, N[p]) for p in ("Ejulve", "Villarluengo", "Cantavieja", "Gargallo", "Castellote", "Monroyo", "Molinos", "Berge", "Aguaviva", "La Ginebrosa", "La Codoñera", "Torrecilla de Alcañiz", "Torrevelilla", "Belmonte de San José", "La Cerollera", "La Mata de los Olmos") if p in N]
    return pueblos("10", "Pueblos pequeños de paso", L, 4, 4, 350)
def e11():
    f, ax = hoja(17, 13.5, "Servicios y radares", "Gasolineras, talleres, hoteles y áreas reales (OSM) a menos de 400 m de nuestras carreteras. Radares en su sitio real."); x = ax[0, 0]; limpio(x); scs(x)
    X = np.vstack([np.vstack([l, (l[1:]+l[:-1])/2]) for _, _, l in reales()]); K = cKDTree(X)
    for r in J("data/tramos.json"):
        for l in r["lineas"]: linea(x, l, "#7D8FA0" if r["version"] == "v0.1" else "#B5BEC6", 3 if r["version"] == "v0.1" else 2)
    T = {"gasolinera": (NA, "s"), "taller": (MO, "D"), "hotel": (VE, "o"), "área de descanso": ("#222", "^")}; n = dict.fromkeys(T, 0)
    for o in J("data/osm/servicios.json")["elements"]:
        t = o["tags"]; k = "gasolinera" if t.get("amenity") == "fuel" else "taller" if t.get("shop") in ("car_repair", "truck_repair", "tyres") else "hotel" if t.get("tourism") in ("hotel", "motel", "hostel") else "área de descanso" if t.get("highway") else None; c = o.get("center", o)
        if k and "lat" in c and K.query(utm(c["lat"], c["lon"]))[0] < 400: x.scatter(*plano(c["lat"], c["lon"]), s=70, c=T[k][0], marker=T[k][1], edgecolors="white", zorder=8); n[k] += 1
    for k, (c, m) in T.items(): x.scatter([], [], s=90, c=c, marker=m, label=f"{k}: {n[k]}")
    for (t, la, lo, v), d in zip(RAD, [(16, 0), (-130, 4), (18, -14), (18, 12), (-50, 28)]): q = plano(la, lo); x.scatter(*q, s=430, c="white", edgecolors=RO, linewidths=4, zorder=10); x.text(*q, v, ha="center", va="center", fontsize=9.5, weight="bold", zorder=11); rotulo(x, q, t, d, 12, weight="bold", color=RO)
    x.scatter([], [], s=170, c="white", edgecolors=RO, linewidths=3, label="radar fijo: 5")
    for k in ("Alcañiz", "Caspe", "Híjar", "Calanda", "Alcorisa", "Andorra", "Monroyo", "Morella", "Cantavieja", "Villarluengo", "Calaceite", "Gandesa", "Montalbán"): rotulo(x, plano(*LL[k]), k, (12, -14), 12)
    x.set_xlim(-54200, -44000); x.set_ylim(52300, 45300); x.legend(loc="lower right", fontsize=13, frameon=False); f.text(.03, .012, "Los datos de servicios solo cubren la comarca y alrededores: hacia Lleida, Tarragona, la costa y Teruel falta descargarlos.", fontsize=11, color="#666")
    return fin(f, "11", "Servicios y radares")
def e12():
    f, ax = hoja(14, 17, "Relieve y carreteras", "Altitud real del IGN (MDT25), de 102 a 1.792 m. Es lo que habrá que rebajar para que las cuestas sean conducibles."); x = ax[0, 0]; limpio(x); relieve(x, (0, 0), 2)
    for v, _, l in reales(): linea(x, l, COL[v], 3 if v == "v0.1" else 2.2, 5)
    for k in ("Alcañiz", "Caspe", "Híjar", "Calanda", "Alcorisa", "Andorra", "Monroyo", "Morella", "Cantavieja", "Villarluengo", "Ejulve", "Gargallo", "Castellote", "Mas de las Matas", "Valdealgorfa"):
        q = np.array(utm(*LL[k]))
        if 700500 < q[0] < 764500: x.scatter(*q, s=45, c="#222", edgecolors="white", zorder=9); rotulo(x, q, k, (8, 6), 13, weight="bold" if k == "Alcañiz" else None)
    x.set_xlim(700000, 765000); x.set_ylim(4485000, 4570000); x.plot([702000, 712000], [4487500]*2, c="#222", lw=4, zorder=20); x.text(707000, 4488200, "10 km reales", ha="center", fontsize=12, path_effects=h(4), zorder=20)
    return fin(f, "12", "Relieve")
def e13():
    R = J("data/tramos_reales.json"); S = [r for r in R if r["version"] in ("v0.1", "v0.6") and "Desvío" not in r["nombre"]]
    f, ax = hoja(17, 17, "Perfiles de altitud", "Altitud real de cada carretera, hasta donde llega el relieve descargado. Todas con la misma escala vertical.", len(S), 1); f.subplots_adjust(.06, .04, .97, 1-1.7/17, 0, .55)
    with tifffile.TiffFile("data/grande/ign/mdt25.tif") as t: Z = t.pages[0].asarray()
    for x, r in zip(ax.flat, S):
        e = np.array([utm(*p) for l in r["lineas"] for p in l]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(e, axis=0).T))]/1000; q = np.arange(0, s[-1], .1); X, Y = np.interp(q, s, e[:, 0]), np.interp(q, s, e[:, 1]); ok = (X > 700100) & (X < 764900) & (Y > 4485100) & (Y < 4569900)
        a = np.where(ok, Z[np.clip((4570000-Y)/25, 0, 3399).astype(int), np.clip((X-700000)/25, 0, 2599).astype(int)], np.nan); c = COL[r["version"]]; x.fill_between(q, a, 0, color=c, alpha=.2); x.plot(q, a, c=c, lw=2.2); x.set_xlim(0, s[-1]); x.set_ylim(0, 1900); x.set_title(r["nombre"], fontsize=13, weight="bold", loc="left"); [x.spines[k].set_visible(False) for k in ("top", "right")]; x.set_ylabel("metros")
        if not ok.all(): x.axvspan(0, 0, color="#ccc"); x.text(.995, .9, "sin dato fuera del recorte", transform=x.transAxes, ha="right", fontsize=10, color="#888")
        K = cKDTree(np.c_[X, Y]); prev = -99
        for k, i in sorted(((p["pueblo"], K.query(utm(float(p["lat"]), float(p["lon"])))) for p in PU if p["tipo"] != "hamlet"), key=lambda i: i[1][1]):
            if i[0] < 700 and ok[i[1]] and q[i[1]]-prev > s[-1]*.07: prev = q[i[1]]; x.plot([prev]*2, [a[i[1]], a[i[1]]+130], c="#777", lw=1); x.text(prev, a[i[1]]+150, k, fontsize=10, ha="center" if s[-1]*.04 < prev < s[-1]*.96 else "left" if prev < s[-1]/2 else "right")
    ax.flat[-1].set_xlabel("km reales", fontsize=12); return fin(f, "13", "Perfiles de altitud")
def e14():
    f, ax = hoja(17, 13.5, "Mapa de fotos por días", "Los nueve días de docs/fotos.md. Las primeras que hacen falta son las del día 1."); x = ax[0, 0]; limpio(x); relieve(x, (0, 0), 3)
    for v, _, l in reales(): x.plot(*l.T, c="#6F6A62", lw=1.6, zorder=3)
    D = [("Día 1: Alcañiz centro", ["Alcañiz"]), ("Día 2: accesos y alrededores", [(41.0625, -.195), (41.0785, -.2005), (41.0238, -.0995), (40.9918, -.2118)]), ("Día 3: Ruta del Silencio", ["Ejulve", (40.7519, -.5964), (40.7309, -.534), (40.6753, -.5489), (40.6934, -.6035), "Villarluengo"]), ("Día 4: pueblos cercanos", ["Calanda", "Alcorisa", "Mas de las Matas", "Castelserás", "Valdealgorfa"]), ("Día 5: norte y oeste", ["Híjar", "Azaila", "Quinto", "Albalate del Arzobispo", "Andorra"]), ("Día 6: este", ["Caspe", "Mequinenza", "Calaceite", "Gandesa", "Corbera d'Ebre"]), ("Día 7: sur", ["Monroyo", "Morella", "Traiguera", "Sant Jordi"]), ("Día 8: N-211 oeste", ["Gargallo", "La Mata de los Olmos", "Castel de Cabra", "Montalbán", "Martín del Río"]), ("Día 9: A-226", ["Castellote", "Bordón", "Mirambel", "Cantavieja", "Fortanete", "Villarroya de los Pinares", "Allepuz", "Cedrillas"])]
    for i, ((t, L), c) in enumerate(zip(D, [RO, NA, MO, VE, AZ, "#00838F", "#6D4C41", "#5E35B1", "#C09000"])):
        x.scatter([], [], s=130, c=c, label=t)
        for p in L: q = utm(*(LL[p] if isinstance(p, str) else p)); x.scatter(*q, s=260, c=c, edgecolors="white", linewidths=1.5, zorder=8+(i == 0)); x.text(*q, i+1, color="w", ha="center", va="center", fontsize=10, weight="bold", zorder=10+(i == 0)); isinstance(p, str) and rotulo(x, q, p, (12, 0), 11)
    x.set_xlim(672000, 806000); x.set_ylim(4478000, 4592000); x.set_aspect("equal"); x.legend(loc="upper left", fontsize=12.5, facecolor=F, framealpha=1); return fin(f, "14", "Mapa de fotos")
def e15():
    f, ax = hoja(17, 13, "Trabajo y proceso", "Arriba, tus horas estimadas por bloque (unas 1.080, sin la memoria). Abajo, cómo se fabrica el mod con un solo comando.", 2, 1); f.subplots_adjust(.2, .04, .95, .87, 0, .2); x, y = ax.flat
    H = [("v0.1 carreteras principales", 80, AZ), ("v0.2 muestra", 40, NA), ("v0.3 a v0.5 Alcañiz y alrededores", 415, NA), ("v0.6 Ruta del Silencio", 45, MO), ("v0.7 carreteras entre pueblos", 20, VE), ("v0.7 los 51 pueblos de paso", 330, VE), ("v0.8 y v0.9 remate", 60, "#777"), ("Fotos e inventario", 92, "#777")]
    x.barh([k[0] for k in H], [k[1] for k in H], color=[k[2] for k in H], height=.62); x.invert_yaxis(); x.set_xticks([]); [s.set_visible(False) for s in x.spines.values()]; x.tick_params(length=0, labelsize=13); [x.text(v+5, i, f"{v} h", va="center", fontsize=13, weight="bold") for i, (_, v, _) in enumerate(H)]
    y.set_position([.03, .04, .94, .36]); y.axis("off"); y.set_xlim(0, 100); y.set_ylim(0, 40)
    P = [("Datos reales", "OSM, IGN, Catastro\ny tus fotos"), ("Pruebas", "13 automáticas\ndel programa"), ("Generador", "C# con TruckLib:\ncarreteras y edificios"), ("Validador", "nodos, piezas y\nreferencias rotas"), ("Paquete", "bajo_aragon.scs"), ("Tu juego", "copia de la versión\nanterior e instala")]
    for i, (t, d) in enumerate(P):
        X = 1+i*16.7; y.add_patch(FancyBboxPatch((X, 20), 13, 14, boxstyle="round,pad=.3,rounding_size=1", fc="white", ec=AZ if i < 5 else VE, lw=2.5)); y.text(X+6.5, 30, t, ha="center", fontsize=14.5, weight="bold"); y.text(X+6.5, 24.5, d, ha="center", va="center", fontsize=11, color="#444")
        if i < 5: y.annotate("", (X+16, 27), (X+13.6, 27), arrowprops=dict(arrowstyle="-|>", lw=2.2, color="#444"))
    y.add_patch(FancyBboxPatch((17.7, 3), 46.7, 9, boxstyle="round,pad=.3,rounding_size=1", fc="#FBE9E2", ec=NA, lw=2)); y.text(41, 7.5, "Si algo falla aquí, no se instala nada y sigue la versión que tenías", ha="center", va="center", fontsize=13); [y.annotate("", (X, 12.6), (X, 19.4), arrowprops=dict(arrowstyle="-|>", lw=1.8, color=NA)) for X in (24.2, 40.9, 57.6)]
    y.text(91, 7.5, "Conduces, haces capturas\ny me dices qué corregir", ha="center", va="center", fontsize=13, color=VE, weight="bold"); return fin(f, "15", "Trabajo y proceso")
E_ = {4: e4, 5: e5, 6: e6, 7: e7, 8: e8, 9: e9, 10: e10, 11: e11, 12: e12, 13: e13, 14: e14, 15: e15}
def uno(n):
    try: return E_[n]()
    except Exception as e:
        import traceback; return f"{n} FALLO " + traceback.format_exc()[-500:]
if __name__ == "__main__":
    os.makedirs(SAL, exist_ok=True); L = [int(a) for a in sys.argv[3:]] or list(E_)
    with ProcessPoolExecutor(5) as p: [print(r) for r in p.map(uno, L)]
