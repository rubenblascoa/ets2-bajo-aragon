"""Travesias de la Ruta del Silencio con sus casas reales. -> salida/silencio/modelos.bin, colocacion.json, choque/*.pmc y choque.json
La carretera va a 1:19,9 y las casas a tamaño real, asi que no cabe el pueblo entero: se coge el trozo de travesia real con mas casas y se lleva, casa a casa, al borde de la nuestra.
Plantas y alturas: Catastro. Color de fachadas y tejados: estimado. Coordenadas: (x, -z) del juego y altura del juego. Lo usa montar.py"""
import json, os, re, struct, sys, zipfile
import numpy as np
sys.path[:0] = ["scripts/red", "scripts/datos", "scripts/replica"]
from geo import utm
from huecos import suelo
import escena as e, fabrica as FA, choque as CH
SAL = "salida/silencio"; RE = json.load(open("salida/relieve.json", encoding="utf-8")); MEDIA = 7.4      # metros del eje a la fachada mas cercana: calzada, arcen y acera
#          Catastro  lat      lon      via     de          a           sitio (fraccion del tramo)  largo  fondo
PUEBLOS = {"gar": ("44121", 40.8361, -.5838, "A-1702", "gargallo", "ejulve", .42, 130., 42.),
           "eju": ("44101", 40.7756, -.5544, "A-1702", "ejulve", "cantavieja", .065, 170., 45.),
           "vil": ("44274", 40.6488, -.5293, "A-1702", "ejulve", "cantavieja", .40, 190., 48.),
           "can": ("44059", 40.5253, -.4062, "A-1702", "ejulve", "cantavieja", .925, 170., 48.)}
class Nada:
    def __getitem__(s, k): return False
def linea(q): q = np.asarray(q, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; return lambda t: np.stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])], -1), s[-1]
def rumbo(f, t, h=4.): d = f(t+h)-f(t-h); return d/np.hypot(*d)
def nuestro(via, de, a):
    for x in RE["enlaces"]:
        if x["via"] == via and {x["de"], x["a"]} == {de, a}: q = np.array(x["nodos"], float)[:, [0, 2]]*(1, -1); return q if x["de"] == de else q[::-1]
def reales():
    """Ejes reales, en UTM: la A-1702 de una pieza (en los datos viene partida justo en los pueblos) y todas las carreteras por separado."""
    T = json.load(open("data/tramos_reales.json", encoding="utf-8")); u = lambda l: [utm(*q) for q in l]
    return np.vstack([u(l) for t in T if t["nombre"].startswith("A-1702") for l in t["lineas"]]), [np.array(u(l)) for t in T for l in t["lineas"] if len(l) > 20]
def catastro(m):
    z = zipfile.ZipFile(f"data/grande/catastro/{m}.zip"); lee = lambda f: z.read(next(n for n in z.namelist() if n.endswith(f))).decode("utf-8"); I, S = {}, {}
    for t in re.findall(r"<bu-ext2d:Building .*?</bu-ext2d:Building>", lee("building.gml"), re.S):
        r = re.search(r"<bu-core2d:reference>(\w+)", t)
        if r: I[r[1]] = dict(uso=(re.search(r"currentUse>([^<]+)", t) or [0, "?"])[1].split("_", 1)[-1], ano=0)
    for t in re.findall(r"<bu-ext2d:BuildingPart .*?</bu-ext2d:BuildingPart>", lee("buildingpart.gml"), re.S):
        r = re.search(r"<base:localId>(\w+)_part", t)[1]; n = int((re.search(r"numberOfFloorsAboveGround>(\d+)", t) or [0, 0])[1]); P = [e.limpia(np.array(p.split(), float).reshape(-1, 2))+e.O for p in re.findall(r"<gml:posList[^>]*>([^<]+)", t)]
        if n and len(P[0]) > 2: S.setdefault(r, []).append((min(n, 5), [p for p in P if len(p) > 2]))
    return {r: (I.get(r, dict(uso="?", ano=0)), v) for r, v in S.items()}
def dentro(P, q):
    """Si cada punto de q cae dentro del poligono P."""
    a, b = P, np.roll(P, -1, 0); q = np.atleast_2d(q)[:, None]; c = (a[:, 1] > q[..., 1]) != (b[:, 1] > q[..., 1]); d = np.where(a[:, 1] == b[:, 1], 1e-9, b[:, 1]-a[:, 1]); return ((c & (q[..., 0] < (b[:, 0]-a[:, 0])*(q[..., 1]-a[:, 1])/d+a[:, 0])).sum(1) % 2) > 0
def denso(P, paso=1.5): b = np.roll(P, -1, 0); return np.vstack([p+(q-p)*np.linspace(0, 1, max(2, int(np.hypot(*(q-p))/paso)+1))[:, None] for p, q in zip(P, b)])
EJES = reales(); from scipy.spatial import cKDTree
VIA = cKDTree(np.vstack([linea(np.array(x["nodos"], float)[:, [0, 2]]*(1, -1))[0](np.arange(0, linea(np.array(x["nodos"], float)[:, [0, 2]])[1], 1.)) for x in RE["enlaces"]]))
PIEZAS = np.array([p["centro"] for p in RE["piezas"]], float)*(1, -1)
def travesia(k):
    m, la, lo, via, de, a, sitio, largo, fondo = PUEBLOS[k]; E = catastro(m); c = np.array(utm(la, lo)); L = EJES[0] if k in ("eju", "vil") else min(EJES[1], key=lambda q: np.hypot(*(linea(q)[0](np.arange(0, linea(q)[1], 5.))-c).T).min()); f, S = linea(L)      # Gargallo lo cruza la N-211 y Cantavieja, la A-226
    s = np.arange(0, S, 2.); X = f(s); T = cKDTree(X); R = {r: np.vstack([denso(q[0]) for _, q in v]) for r, (_, v) in E.items()}; D = {}
    for r, p in R.items():
        d, i = T.query(p); j = d.argmin(); D[r] = (d[j], s[i[j]], np.median(s[i]))
    cerca = np.array([v[1] for v in D.values() if v[0] < 14]); ini = max(np.arange(0, S-largo, 5.), key=lambda x: ((cerca >= x) & (cerca < x+largo)).sum()); g, G = linea(nuestro(via, de, a)); g0 = np.clip(sitio*G-largo/2, 25, G-largo-25); O, hecho = [], []
    for r, (dist, s0, sm) in sorted(D.items(), key=lambda t: t[1][0]):
        if dist > fondo or not ini <= sm < ini+largo: continue
        t0 = rumbo(f, sm); t1 = rumbo(g, sm-ini+g0); an = np.arctan2(t1[1], t1[0])-np.arctan2(t0[1], t0[0]); M = np.array([[np.cos(an), np.sin(an)], [-np.sin(an), np.cos(an)]]); N = np.array([-t1[1], t1[0]]); o = f(sm); lado = np.sign((R[r].mean(0)-o)@np.array([-t0[1], t0[0]])) or 1.
        for extra in (0, *np.arange(.5, 9, .5)):                     # se aparta lo justo de la calzada, como mucho 9 m
            mv = lambda p: (p-o)@M+g(sm-ini+g0)+N*lado*extra; p = mv(R[r]); d = VIA.query(p)[0].min()
            if d >= MEDIA and not any(np.hypot(*(p.mean(0)-c_)) < r_+30 and (dentro(P_, p+(p.mean(0)-p)*.03).any() or dentro(mv(E[r][1][0][1][0]), D_+(D_.mean(0)-D_)*.03).any()) for P_, D_, c_, r_ in hecho): break
        else: continue
        if np.hypot(*(PIEZAS-p.mean(0)).T).min() < 30: continue
        v = [(r, E[r][0], n, [mv(a_) for a_ in q]) for n, q in E[r][1]]; O += v
        for _, _, _, q in v: P_ = q[0]; hecho.append((P_, denso(P_), P_.mean(0), np.hypot(*(P_-P_.mean(0)).T).max()))
    return k, O, (float(ini), float(g0), float(largo), float(G))
TEJAS = [e.h(c) for c in "B98A63 A9775A C49A74 9E6F55 B58C6C A88468".split()]; PARED = [e.h(c) for c in "F4EBD8 EADBBE FFF8EA E2CBA4 F0E0C4 E6D0AC FFFDF4 DCC49E F2E6CC D8B98E".split()]      # piedra y enlucido del Maestrazgo, estimado
def tejado(r, p, n, H_):
    t = np.array(TEJAS[sum(map(ord, r)) % len(TEJAS)]); a = np.radians(np.arange(0, 180, 5)); ej = np.stack([np.cos(a), np.sin(a)], 1); c = p.mean(0); pr = (p-c)@ej.T; g = int(np.argmin(np.ptp(pr, 0))); W = np.ptp(pr[:, g]); return t**1.7*np.array((1., .93, .88)), True, c, ej[g], (pr[:, g].max()+pr[:, g].min())/2, W, .32 if W < 22 else .12
ALT = lambda p: (lambda q: suelo(np.c_[q[:, 0], 0*q[:, 0], -q[:, 1]]))(np.atleast_2d(np.asarray(p, float)))
def prepara(X):
    """Las herramientas de Alcañiz, con el suelo de aqui: se lee una vez, en una rejilla de 1 m alrededor de los puntos X."""
    from scipy.ndimage import map_coordinates
    lo = np.floor(X.min(0))-25; n = (np.ceil(np.ptp(X, 0))+52).astype(int); gx, gy = np.meshgrid(*(lo[i]+np.arange(n[i]) for i in (0, 1))); H = ALT(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
    def alt(p): q = np.asarray(p, float)-lo; v = map_coordinates(H, [q[..., 1].ravel(), q[..., 0].ravel()], order=1, mode="nearest").reshape(q.shape[:-1]); return v if q.ndim > 1 else float(v)
    e.alt = alt; FA.PATIO = Nada(); FA.tejado = tejado; e.GAMA = e.GAMA_ALTA = PARED; e.VISTO = {}; FA.tiendas.tramo = lambda P, Q: []; FA.tiendas.pon = lambda *a: None
def modelos(a):
    k, O = a; prepara(np.vstack([x[3][0] for x in O])); POL = [(q[0], q[0].min(0), q[0].max(0)) for *_, q in O]; e.hay = lambda p: any((p >= lo).all() and (p <= hi).all() and dentro(P, p)[0] for P, lo, hi in POL)
    G, casa, S = {}, {}, []                                            # un modelo por cuadro de 60 m; una casa nunca se reparte entre dos
    for x in O: G.setdefault(casa.setdefault(x[0], tuple(np.floor(x[3][0].mean(0)/60).astype(int))), []).append(x)
    for i, t in enumerate(sorted(G)):
        A = np.vstack([q[0] for *_, q in G[t]]); o = FA.origen(A); L0, L1 = FA.Pieza(o), FA.Pieza(o); [FA.edificio(L0, L1, *x) for x in G[t]]; S.append(FA.empaqueta(f"sil_{k}{i:02d}", A, L0, L1, len({x[0] for x in G[t]})))
    return S
def guarda(out, col):
    """Modelos y choque, en el mismo formato que la ciudad."""
    os.makedirs(f"{SAL}/choque", exist_ok=True); [os.remove(f"{SAL}/choque/{f}") for f in os.listdir(f"{SAL}/choque")]; G, S, mal = {}, [], 0
    for c in (c for m in col for c in m.pop("c")):
        if VIA.query(np.array(c[:2])+np.linspace(-.5, .5, 9)[:, None]*c[5]*np.array(c[3:5]))[0].min() < 5.5: mal += 1; continue
        G.setdefault(tuple(np.floor(np.array(c[:2])/64).astype(int)), []).append(c)
    for i, (k, C) in enumerate(sorted(G.items())):
        o = *((np.array(k)+.5)*64).tolist(), float(np.median([c[2] for c in C])); t = f"cs_{i:03d}"; S.append(dict(t=t, x=o[0], y=o[1], z=o[2], r=round(max(np.hypot(c[0]-o[0], c[1]-o[1])+c[5]/2 for c in C), 1))); open(f"{SAL}/choque/{t}.pmc", "wb").write(CH.pmc([((c[0]-o[0], c[1]-o[1], c[2]-o[2]), *c[3:]) for c in C]))
    open(f"{SAL}/modelos.bin", "wb").write(struct.pack("<i", len(FA.MAT))+b"".join(struct.pack("<i", len(x))+x.encode() for x in FA.MAT)+struct.pack("<i", len(out))+b"".join(out)); json.dump(col, open(f"{SAL}/colocacion.json", "w"), indent=0); json.dump(S, open(f"{SAL}/choque.json", "w")); print(len(out), "modelos;", len(S), "cuadros con", sum(map(len, G.values())), "cajas de choque; quitadas por pisar calzada:", mal)
