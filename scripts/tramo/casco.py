"""Casco de Alcañiz: casas en hilera a los dos lados de cada calle real, con las plantas y el uso del edificio de Catastro que hay en ese punto.
Como el casco va a 1:2 y los edificios a tamaño real, cabe uno de cada dos o tres. Se añaden a data/tramo_vestido.json, detras de vestir.py.
Uso: python scripts/tramo/casco.py"""
import json, math, random, re, sys, zipfile
import numpy as np
from collections import Counter, defaultdict
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree
sys.path[:0] = ["scripts/tramo", "scripts/red", "scripts/datos"]; sys.stdout.reconfigure(encoding="utf-8"); random.seed(44013)
from modelos import C, MED, SIRVE, caja
from geo import utm
from relieve import ALC, R1, a_real
ALC = np.array(ALC); LIM = R1*.97; R = json.load(open("data/red.json", encoding="utf-8")); V = json.load(open("data/tramo_vestido.json", encoding="utf-8")); V["edificios"] = [b for b in V["edificios"] if not b.get("casco")]
# --- UTM -> juego, invirtiendo a_real con una malla ---
g = np.arange(-LIM-60, LIM+61, 12.); M = np.stack(np.meshgrid(g, g, indexing="ij"), -1).reshape(-1, 2)+ALC; a_juego = LinearNDInterpolator(a_real(M)[0], M)
def edificios():
    z = zipfile.ZipFile("data/grande/catastro/44013.zip"); lee = lambda f: z.read(next(n for n in z.namelist() if n.endswith(f))).decode("utf-8"); G = {}
    for t in re.findall(r"<bu-ext2d:BuildingPart .*?</bu-ext2d:BuildingPart>", lee("buildingpart.gml"), re.S):
        n = int((re.search(r"numberOfFloorsAboveGround>(\d+)", t) or [0, 0])[1]); ref = re.search(r"<base:localId>(\w+)_part", t)[1]; p = np.array(re.search(r"<gml:posList[^>]*>([^<]+)", t)[1].split(), float).reshape(-1, 2)
        a = abs(np.dot(p[:, 0], np.roll(p[:, 1], 1))-np.dot(p[:, 1], np.roll(p[:, 0], 1)))/2; G.setdefault(ref, []).append((n, a, *p.mean(0)))
    uso = {re.search(r"<base:localId>(\w+)<", t)[1]: (re.search(r"currentUse>([^<]+)", t) or [0, "?"])[1].split("_", 1)[-1] for t in re.findall(r"<bu-ext2d:Building .*?</bu-ext2d:Building>", lee("building.gml"), re.S)}
    for ref, L in G.items():
        ar = sum(a for _, a, *_ in L); al = max((n for n, a, *_ in L if a > .15*ar), default=0)
        if ar >= 35 and al: yield ref, al, uso.get(ref, "?"), ar, np.average([l[2:] for l in L], axis=0, weights=[l[1]+1e-6 for l in L])
CACHE = "salida/catastro_casco.json"                              # leer el GML cuesta 30 s: se guarda lo leido
import os
if not os.path.exists(CACHE): json.dump([[*b[:4], list(b[4])] for b in edificios()], open(CACHE, "w"))
B = json.load(open(CACHE)); PB = a_juego(np.array([b[4] for b in B])); ok = np.isfinite(PB[:, 0]) & (np.hypot(*(PB-ALC).T) < LIM); B = [b for b, o in zip(B, ok) if o]; PB = PB[ok]; tb = cKDTree(PB); print(len(B), "edificios reales en el casco")
# --- ejes: primero las carreteras de la red, luego las calles ---
def muestra(x, paso=1.): s = np.r_[0, np.cumsum(np.hypot(*np.diff(x, axis=0).T))]; q = np.arange(0, s[-1], paso); return np.c_[np.interp(q, s, x[:, 0]), np.interp(q, s, x[:, 1])]
red = [muestra(np.array(e["eje"])) for e in R["enlaces"]]; tr = cKDTree(np.vstack(red)); from rio import rio
agua = cKDTree(rio(R)); con_acera = {tuple(t) for t in V["acera"]}
calles = [muestra(a_juego(np.array([utm(*p) for p in c]))) for c in json.load(open("data/calles_alcaniz.json", encoding="utf-8")) if len(c) > 1]
calles = [c for c in calles if len(c) > 8 and np.isfinite(c).all() and np.hypot(*(c-ALC).T).max() < LIM]; calles.sort(key=len, reverse=True); tc = cKDTree(np.vstack(calles)); largas = [c for c in calles if len(c) > 75]; tl = cKDTree(np.vstack(largas)); print(len(calles), "calles")
centros = [(np.array(p["centro"]), {"R": 40, "G": 75, "E": 75}.get(p["tipo"][0], 26)) for p in R["piezas"]]
CAS = next(np.array([b["x"], b["z"]]) for b in V["edificios"] if b["s"] < 0); centros.append((CAS, 62))
x1, x2 = (next(np.array(e["eje"]) for e in R["enlaces"] if {e["de"], e["a"]} == t) for t in ({"acceso_oeste", "n232_n211"}, {"a1409_n232a", "a2405_a1409"})); dp, kp = cKDTree(x1).query(x2)
centros.append((x2[dp.argmin()], 75))                             # sin casas junto al paso inferior de la A-1409: su explanada taparia la carretera de abajo
celda = defaultdict(list); K = 40.
def esquinas(c, d, a, b): n = np.array([-d[1], d[0]]); return np.array([c+d*a+n*b, c+d*a-n*b, c-d*a-n*b, c-d*a+n*b])
def choca(P, Q):
    for A in (P, Q):
        for i in (0, 1):
            v = A[i+1]-A[i]; v = v/np.hypot(*v); p, q = P@v, Q@v
            if p.max() <= q.min()+.02 or q.max() <= p.min()+.02: return False
    return True
def claves(P): a, b = np.floor(P.min(0)/K).astype(int), np.floor(P.max(0)/K).astype(int); return [(i, j) for i in range(a[0], b[0]+1) for j in range(a[1], b[1]+1)]
def pon(P):
    for k in claves(P): celda[k].append(P)
for b in V["edificios"]: pon(np.array(b["planta"]))
BORDE = np.array([[u, v] for u in np.linspace(-1, 1, 7) for v in np.linspace(-1, 1, 5)])
def libre(P, sep_red, sep_calle, calle=tc):
    c = P.mean(0); q = c+BORDE[:, :1]*(P[0]-P[3])/2+BORDE[:, 1:]*(P[0]-P[1])/2
    if agua.query(q)[0].min() < 19 or tr.query(q)[0].min() < sep_red or calle.query(q)[0].min() < sep_calle or any(np.hypot(*(q-o).T).min() < r for o, r in centros): return False
    return not any(choca(P, o) for k in claves(P) for o in celda[k])
usado = defaultdict(list); sal = []; FICHAS = [(t, cara, tipo, pl, v, *caja(t, cara)) for t, cara, tipo, pl, vs in C for v in vs]
def candidatos(b, o, cerca):
    ref, pl, uso, ar, _ = b; tipos = SIRVE.get(uso, SIRVE.get("2_"+uso, {"casa"})); pl = min(pl, 5); L = []
    if uso == "residential": tipos = {"casa"} if pl <= 2 else {"piso"} if pl >= 4 else {"casa", "piso"}
    for t, cara, tipo, p, v, w, f, cx, fr in FICHAS:
        if tipo not in tipos or w > 45 and ar < 500: continue
        if any(np.hypot(*(o-q)) < cerca for q in usado[t, v]): continue
        L.append((abs(p-pl)*.8+abs(math.log(w*f/max(ar, 50)))*.5+random.random()*.9, t, v, cara, w, f, cx, fr))
    return sorted(L)[:4]
gastado = set()
def hilera(x, retiro, sep_calle, cerca, vista, calle=tc):
    d = np.gradient(x, axis=0); d /= np.hypot(*d.T)[:, None]
    for sg in (1, -1):
        s = 3.
        while s < len(x)-4:
            i = int(s); n0 = np.array([-d[i][1], d[i][0]])*sg; o0 = x[i]+n0*(retiro+5); k = next((int(k) for dist, k in zip(*tb.query(o0, k=12)) if dist < 22 and int(k) not in gastado), None)
            if k is None: s += 4; continue                         # ahi no hay casas en la realidad
            for _, t, v, cara, w, f, cx, fr in candidatos(B[k], o0, cerca):
                m = int(s+w/2)
                if m >= len(x)-1: continue
                u = x[min(m+3, len(x)-1)]-x[max(m-3, 0)]; u /= np.hypot(*u); n = np.array([-u[1], u[0]])*sg; P = esquinas(x[m]+n*(retiro+f/2), u, w/2-.05, f/2)
                if not libre(P, 9.6, sep_calle, calle): continue
                h = -n; yaw = math.atan2(-h[0], -h[1]) if cara == "-z" else math.atan2(h[0], h[1]); dcha = np.array([-h[1], h[0]]); pos = x[m]+n*(retiro+fr)-dcha*cx
                pon(P); gastado.add(k); usado[t, v].append(o0); alto = float(MED[t]["alto_y"])
                sal.append(dict(modelo=t, variante=v, aspecto=MED[t]["aspectos"].split(",")[0], x=round(float(pos[0]), 2), z=round(float(pos[1]), 2), giro=round(yaw, 4), planta=P.round(2).tolist(), real=B[k][0], uso=B[k][2], s=1, casco=1, vista=max(vista, 700 if alto > 14 else 0)))
                s += w; break
            else: s += 3
for e, x in zip(R["enlaces"], red):
    if np.hypot(*(x-ALC).T).min() < LIM: hilera(x, 10.4, 4.8, 80, 600)
n1 = len(sal)
for x in calles: hilera(x, 5.4, 4.8, 45, 450)
n2 = len(sal)                                                      # casco viejo: los callejones quedan a menos distancia que el fondo de una casa; solo guardan hueco las calles largas
for x in calles: hilera(x, 4.6, 4.2, 30, 600, tl)
URBANAS = [("n232a_n211a", "a1409_n232a"), ("a1409_n232a", "avda_aragon_sur"), ("avda_aragon_sur", "ronda_sur"), ("n232a_n211a", "ronda_belchite"), ("ronda_belchite", "camino_via"), ("galan_bergua", "n211a_avda_aragon"),
           ("avda_aragon_sur", "n211a_avda_aragon"), ("n211a_avda_aragon", "avda_aragon_norte"), ("avda_aragon_norte", "galan_bergua"), ("avda_aragon_norte", "ronda_belchite"), ("poligono_norte", "gasolinera")]
assert all(any((e["de"], e["a"]) == u for e in R["enlaces"]) for u in URBANAS); V["farolas_via"] = [list(u) for u in URBANAS]; V["acera"] = [a for a in V["acera"] if tuple(a) not in URBANAS]+[list(u) for u in URBANAS[:-1]]
V["edificios"] += sal; json.dump(V, open("data/tramo_vestido.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print(f"casco: {n1} edificios en las carreteras y {n2-n1} en las calles y {len(sal)-n2} en el casco viejo; {len(usado)} fachadas distintas; mas usadas", Counter(b["modelo"] for b in sal).most_common(6))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection
fig, ax = plt.subplots(figsize=(13, 13)); [ax.plot(*c.T, c="#bbb", lw=1) for c in calles]; [ax.plot(*c.T, c="k", lw=3) for c in red]; col = {"casa": "#d98", "piso": "#c55", "nave": "#69c", "tienda": "#6b6", "oficina": "#a7c", "bar": "#db5", "hotel": "#5bb"}; T = {c[0]: c[2] for c in C}
ax.add_collection(PolyCollection([b["planta"] for b in V["edificios"]], facecolor=[col.get(T.get(b["modelo"]), "#222") for b in V["edificios"]], ec="k", lw=.3)); ax.scatter(*PB.T, s=1, c="#999"); ax.set_xlim(ALC[0]-LIM, ALC[0]+LIM); ax.set_ylim(ALC[1]+LIM, ALC[1]-LIM); ax.set_aspect("equal"); fig.tight_layout(); fig.savefig("salida/casco.png", dpi=75)
