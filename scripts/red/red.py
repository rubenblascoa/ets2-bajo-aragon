"""Red de la v0.1: cruces elegidos a mano, trazado sacado de OSM. -> data/red.json y salida/red.png
Uso: python scripts/red/red.py"""
import heapq, itertools, json, math, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
sys.path[:0] = ["scripts/red"]
from grafo import grafo
from tramos_geo import de_v02, CIU
sys.stdout.reconfigure(encoding="utf-8")
# posicion de los nodos de cada pieza, leida de su .ppd (ba11 geometria)
PIEZA = {"T": ("ibe87", [(-18, 0), (0, -18), (0, 18)]), "X": ("ibe85", [(-18, 0), (0, -18), (18, 0), (0, 18)]),
         "R3": ("ibe88", [(0, -36.2), (36.2, 0), (0, 36.2)]), "R4": ("ibe86", [(0, -36.2), (36.2, 0), (0, 36.2), (-36.2, 0)]),
         "G": ("ibe276", [(60.1, -13.8), (-66.7, -13.8)]), "E": ("ibe250", [(11.3, 42.)])}
SALE = {"G": [(1, 0), (-1, 0)], "E": [(0, 1)]}          # rumbo de salida de cada nodo; en los cruces es el del propio brazo
_g = math.radians(CIU["giro"]); loc = lambda x, y: (round(math.cos(_g)*x+math.sin(_g)*y+CIU["x"], 1), round(math.sin(_g)*x-math.cos(_g)*y+CIU["z"], 1))      # metros reales desde la Plaza de España -> juego
OESTE = lambda *q: tuple(loc(*p) for p in q)
# La Ruta del Silencio, con su forma real a escala (decision 041)
_S = json.load(open("data/silencio.json", encoding="utf-8"))
def SIL(t): return [(round(x+_S["mueve"][0], 1), round(z+_S["mueve"][1], 1)) for x, z in _S[t]]
# nombre: tipo, centro. En las T, el primer brazo de BRAZOS es el que acaba (la via que cede el paso)
# Los de dentro de Alcañiz los pone la ciudad a tamano real (scripts/replica/red_ciudad.py); aqui, las afueras
CRUCES = {
 "acceso_oeste": ("R4", *loc(-2640, -80)), "a1415": ("T", *loc(-2080, 820)), "te35": ("T", *loc(-2230, 610)), "tev7033": ("T", *loc(-2380, 440)),
 "te35_tev7033": ("T", -50087, 47034), "te35_tev7032": ("T", -49536, 46693), "a1415_tev1336": ("T", *loc(-2860, 260)), "motorland": ("T", *loc(-2845, -236)),
 "acceso_este": ("R3", -48258, 49704), "n232_n211": ("T", -48253, 49869), "a2407_n232": ("T", -47990, 49864), "valdealgorfa": ("R4", -47758, 49893),
 "las_horcas": ("T", -47961, 49469), "almazara": ("E", -47833, 49586),
 "estanca": ("T", -50485, 49538), "gargallo": ("T", *SIL("gargallo_ejulve")[0]), "ejulve": ("T", *SIL("ejulve_villarluengo")[0]), "cantavieja": ("E", *SIL("villarluengo_cantavieja")[-1]),
 "a2405": ("T", *loc(-1600, -740)), "a1408": ("X", -50388, 48865), "a2405_a1409": ("T", -49632, 49569), "castelseras": ("R4", -49341, 49902), "a2407_a1410": ("X", -48605, 50113)}
SALIDAS = json.load(open("data/salidas_ciudad.json", encoding="utf-8")) | json.load(open("data/salida_circuito.json", encoding="utf-8"))          # donde empiezan la ciudad y el circuito: punto y rumbo fijos
v2 = lambda *p: tuple(float(round(a, 1)) for a in de_v02(p))                     # extremos elegidos sobre el mapa de la v0.2
# (via, desde, hasta, puntos de paso). Un punto (x, z) en vez de un cruce es un extremo cortado
E_ = [("N-232", "zaragoza", "a1415", OESTE((-1715, 1650), (-1810, 1400), (-1920, 1100))), ("N-232", "a1415", "te35", ()), ("N-232", "te35", "tev7033", ()), ("N-232", "tev7033", "acceso_oeste", OESTE((-2580, 280), (-2700, 120))),
 ("N-232", "s_n232_oeste", "acceso_oeste", ()), ("N-232", "n232_n211", "s_n232_este", ((-48408, 49884), (-48572, 49884), (-48708, 49852), (-48795, 49780))), ("N-232", "n232_n211", "a2407_n232", ()), ("N-232", "a2407_n232", "valdealgorfa", ()), ("N-232", "valdealgorfa", (-47598, 50094), ((-47688, 49983),)), ("N-420", "valdealgorfa", v2(-47900, 49238), []),
 ("N-232a", "acceso_oeste", "s_zaragoza", ()), ("N-232a", "acceso_este", "s_ronda_sur", ((-48395, 49744), (-48498, 49769), (-48583, 49763), (-48636, 49728))), ("enlace", "acceso_este", "n232_n211", []),
 ("N-211", "s_morella", "las_horcas", []), ("N-211", "las_horcas", "acceso_este", ((-48065, 49547), (-48202, 49588), (-48253, 49634))), ("calle", "las_horcas", "almazara", []), ("N-211", (-48628, 46776), "s_caspe", ((-48433, 46831), (-48183, 46914), (-47933, 47075), (-47733, 47292), (-47623, 47488), (-47615, 47607))),
 ("N-211", "acceso_oeste", "a2405", OESTE((-2745, -250), (-2640, -430), (-2300, -580), (-1900, -670))), ("N-211", "a2405", "a1408", ()), ("N-211", "a1408", "estanca", ((-50375, 48965), (-50342, 49090), (-50285, 49280), (-50232, 49430), (-50232, 49510), (-50290, 49565), (-50385, 49565))),
 ("N-211", "estanca", "gargallo", ((-50600, 49505), (-50720, 49495), (-50850, 49465))), ("N-211", "gargallo", (-51170, 49470), ((-51080, 49448),)), ("acceso", "s_estanca", "estanca", ()),
 ("A-1702", "gargallo", "ejulve", tuple(SIL("gargallo_ejulve")[1:-1])), ("A-1702", "ejulve", "cantavieja", tuple(SIL("ejulve_villarluengo")[1:]+SIL("villarluengo_cantavieja")[1:-1])), ("A-2403", "ejulve", SIL("majalinos")[-1], tuple(SIL("majalinos")[1:-1])),
 ("TE-V-7033", "tev7033", "te35_tev7033", OESTE((-2100, 510), (-1800, 660))), ("TE-35", "te35", "te35_tev7033", OESTE((-2050, 680), (-1800, 800))), ("TE-35", "te35_tev7033", "te35_tev7032", []), ("TE-V-7032", "te35_tev7032", "s_tev7032", []), ("TE-V-7032", "te35_tev7032", (-49293, 46524), ((-49423, 46614),)),
 ("A-1415", "a1415", "a1415_tev1336", OESTE((-2380, 740), (-2680, 530))), ("A-1415", "a1415_tev1336", loc(-2990, -60), ()), ("TE-V-1336", "a1415_tev1336", "motorland", OESTE((-2835, 60),)), ("TE-V-1336", "motorland", "a1408", OESTE((-2740, -480), (-2400, -700), (-1900, -850))), ("calle", "s_motorland", "motorland", ()), ("A-2405", "a2405", "a2405_a1409", []), ("A-1409", "a2405_a1409", "s_a1409", []), ("A-1409", "a2405_a1409", "castelseras", []), ("A-1409", "castelseras", v2(-48900, 49519), []), ("A-1408", "a1408", "castelseras", []), ("A-1410", "castelseras", "a2407_a1410", []), ("A-1410", "a2407_a1410", "valdealgorfa", ((-48403, 50124), (-48151, 50084), (-47919, 50004))), ("A-2407", "a2407_n232", "a2407_a1410", ((-47992, 49939), (-48060, 49979), (-48202, 49989), (-48456, 49989), (-48577, 50013))), ("A-2407", "a2407_a1410", (-48612, 50294), ())]
def _sentido(e):                                  # donde la calle de la ciudad llega al borde, nuestra carretera sale; donde sale, llega
    v, a, b, q = e; g = a in SALIDAS and SALIDAS[a]["punta"] == "a" or b in SALIDAS and SALIDAS[b]["punta"] == "b"; return (v, b, a, q[::-1]) if g else e
E_ = [_sentido(e) for e in E_]
CEDE = {"a1415": "A-1415", "te35": "TE-35", "tev7033": "TE-V-7033", "te35_tev7033": "TE-V-7033", "te35_tev7032": "TE-35", "a1415_tev1336": "TE-V-1336", "motorland": "calle", "n232_n211": "enlace", "las_horcas": "calle", "a2407_n232": "A-2407", "a2405": "A-2405", "estanca": "acceso", "gargallo": "A-1702", "ejulve": "A-2403", "a2405_a1409": "A-1409>s_a1409"}
RADIOS = {"A-1702": 30., "A-2403": 30.}             # las de montaña conservan sus curvas cerradas: a 30 m un trailer pasa pisando la linea
RADIO = 60.                                       # m: por debajo, un trailer invade el otro carril
u = lambda v: v/np.hypot(*v)

def camino(P, A, a, b, via, paso):
    """Dijkstra que prefiere la via pedida; entra y sale por el punto del grafo mas cercano."""
    K = [k for k in A if any(w["ref"] == via for w in A[k].values())]; Q = np.array([P[k] for k in K]); cerca = lambda p: K[int(np.argmin(np.hypot(*(Q-p).T)))]
    R = [np.array(a, float)]
    for s, t in itertools.pairwise([cerca(np.array(a)), *[cerca(np.array(p)) for p in paso], cerca(np.array(b))]):
        D, ant, cola, n = {s: 0}, {}, [(0, 0, s)], itertools.count(1)
        while cola:
            d, _, k = heapq.heappop(cola)
            if k == t: break
            if d > D[k]: continue
            for q, w in A[k].items():
                e = d+np.hypot(*(P[k]-P[q]))*(1 if w["ref"] == via else 1.5 if w["ref"] == "union" else 6)
                if e < D.get(q, 1e18): D[q] = e; ant[q] = k; heapq.heappush(cola, (e, next(n), q))
        if t not in D: raise SystemExit(f"{via}: sin camino de {a} a {b}")
        c = [t]
        while c[-1] != s: c.append(ant[c[-1]])
        R += [P[k] for k in c[::-1]]
    return np.array([*R, np.array(b, float)])

def remuestrear(q, paso):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; m = np.r_[True, np.diff(d) > 1e-6]; q, d = q[m], d[m]
    s = np.linspace(0, d[-1], max(3, round(d[-1]/paso)+1)); return np.c_[np.interp(s, d, q[:, 0]), np.interp(s, d, q[:, 1])]
def radio(q):
    a, b, c = q[:-2], q[1:-1], q[2:]; A2 = abs((b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]))
    return np.hypot(*(a-b).T)*np.hypot(*(b-c).T)*np.hypot(*(a-c).T)/(2*np.maximum(A2, 1e-9))
def suavizar(q, a, da, b, db, RADIO=RADIO):
    """Prueba varias longitudes de salida recta y se queda con la curva mas abierta."""
    d = np.hypot(*((q[-1] if b is None else b)-(q[0] if a is None else a)))
    if d > 110: return _suavizar(q, a, da, b, db, 30., RADIO)
    return max((_suavizar(q, a, da, b, db, d*f, RADIO) for f in (.08, .15, .22, .3, .38, .45)), key=lambda r: min(r[1], RADIO)-.001*len(r[0]))

def _suavizar(q, a, da, b, db, k0, RADIO=RADIO):
    """Curva suave del nodo a (rumbo de salida da) al b (rumbo de llegada db) lo mas parecida a q.

    Minimos cuadrados: parecerse al trazado real + poca curvatura, con extremos y rumbos fijos.
    Donde el radio no llega a RADIO se sube la rigidez solo alli, y se repite."""
    import scipy.sparse as sp
    from scipy.sparse.linalg import spsolve
    a = q[0] if a is None else a; b = q[-1] if b is None else b; H = 3.
    k = k0 if da is not None else 0.; k2 = k0 if db is not None else 0.
    c = q[(np.hypot(*(q-a).T) > k+15) & (np.hypot(*(q-b).T) > k2+15)]
    i = [a] if da is None else [a, a+da*k]; f = [b] if db is None else [b+db*k2, b]
    r = remuestrear(np.array([*i, *c, *f]), H); n = len(r); fijo = np.zeros(n, bool); fijo[[0, -1]] = True
    if da is not None: r[1] = a+da*H; fijo[1] = True
    if db is not None: r[-2] = b+db*H; fijo[-2] = True
    D = sp.diags([1., -2., 1.], [0, 1, 2], shape=(n-2, n)).tocsr(); peso = np.full(n-2, 30.); pega = np.full(n, .02); libre = ~fijo; mejor = None
    for vuelta in range(60):
        M = (D.T@sp.diags(peso)@D+sp.diags(pega)).tocsr(); s = r.copy()
        s[libre] = spsolve(M[libre][:, libre].tocsc(), pega[libre, None]*r[libre]-M[libre][:, fijo]@r[fijo])
        R = radio(s); m = R.min() if n > 2 else 1e9
        if mejor is None or m > mejor[1]: mejor = (s, m, vuelta)
        if m >= RADIO: break
        mal = maximum_filter1d((R < RADIO*1.05).astype(np.uint8), 15, mode="constant") > 0; peso[mal] = np.minimum(peso[mal]*1.6, 1e6); pega[1:-1][mal] = np.maximum(pega[1:-1][mal]*.8, 1e-5)
    return mejor

def unir(P, A):
    """Une los extremos sueltos con lo que tengan a menos de 90 m: ahi OSM tiene un ramal sin numero que no se ha cargado."""
    from scipy.spatial import cKDTree
    from scipy.sparse.csgraph import connected_components
    K = list(A); N = {k: i for i, k in enumerate(K)}; Q = np.array([P[k] for k in K]); t = cKDTree(Q)
    import scipy.sparse as sp
    ij = np.array([(N[a], N[b]) for a in K for b in A[a]]); comp = connected_components(sp.coo_matrix((np.ones(len(ij)), ij.T), (len(K),)*2))[1]
    for a in [k for k in K if len(A[k]) == 1]:
        for j in t.query_ball_point(P[a], 90):
            if comp[j] != comp[N[a]] : A[a].setdefault(K[j], dict(ref="union", via=0, vel=None, sent=False, puente=False)); A[K[j]].setdefault(a, A[a][K[j]])

def orientar(piezas, enl):
    """El nodo de origen de una pieza tiene que recibir la carretera (no iniciarla). Emparejamiento pieza-tramo y giro de los tramos."""
    from scipy.optimize import linear_sum_assignment
    c = np.full((len(piezas), len(enl)), 1e6)
    for i, p in enumerate(piezas):
        for j, e in enumerate(enl):
            if e["a"] == p["nombre"]: c[i, j] = 1
            elif e["de"] == p["nombre"] and e["a"] not in SALIDAS: c[i, j] = 2
    for i, j in zip(*linear_sum_assignment(c)):
        p, e = piezas[i], enl[j]
        if c[i, j] > 10: raise SystemExit(f"{p['nombre']}: ningun tramo puede llegar a su origen")
        if c[i, j] == 2: e["de"], e["a"], e["nodo_de"], e["nodo_a"], e["eje"] = e["a"], e["de"], e["nodo_a"], e["nodo_de"], e["eje"][::-1]
        p["origen"] = e["nodo_a"]

def _grafo():
    """El grafo de OSM ya unido. Se guarda: solo se rehace si cambian los datos o quien lo calcula."""
    import glob, hashlib, os, pickle
    k = hashlib.md5("".join(f"{f}{os.stat(f).st_size}{os.stat(f).st_mtime_ns}" for f in sorted([*glob.glob("data/osm/*.json"), "data/escala_juego.json", "scripts/red/grafo.py", "scripts/datos/tramos_geo.py"])).encode()).hexdigest(); c = f"salida/grafo_{k[:12]}.pkl"
    if not os.path.exists(c):
        P, A, rot = grafo(); unir(P, A)
        for v in glob.glob("salida/grafo_*.pkl"): os.remove(v)
        pickle.dump((P, dict(A), rot), open(c, "wb"))
    return pickle.load(open(c, "rb"))
def montar():
    P, A, rot = _grafo(); Z = json.load(open("data/ruta_escala.json", encoding="utf-8")); z0, z1 = np.array(Z["nodos"][0]), np.array(Z["nodos"][1])
    C = {k: np.array(v[1:], float) for k, v in CRUCES.items()} | {k: np.array(v["p"]) for k, v in SALIDAS.items()}; T = []
    for via, a, b, paso in E_:
        pa = z0 if a == "zaragoza" else C[a] if isinstance(a, str) else np.array(a, float); pb = C[b] if isinstance(b, str) else np.array(b, float)
        T.append(np.array([pa, *paso, pb], float) if via in ("calle", "enlace") or isinstance(paso, tuple)   # tupla: trazado a mano
                  else camino(P, A, pa, pb, via, paso))
    brazos = {k: [] for k in CRUCES}
    for i, (via, a, b, _) in enumerate(E_):
        for lado, n in ((0, a), (1, b)):
            if n in CRUCES:
                q = T[i] if lado == 0 else T[i][::-1]; d = np.hypot(*(q-C[n]).T); j = int(np.argmax(d > 75)) if (d > 75).any() else len(q)-1
                brazos[n].append((i, lado, math.atan2(*(q[j]-C[n])[::-1]), via))
    piezas, sitio = [], {}
    for n, B in brazos.items():
        t = CRUCES[n][0]; tok, N = PIEZA[t]; S = np.array(SALE.get(t) or [u(np.array(q)) for q in N], float)
        if len(B) != len(N): raise SystemExit(f"{n}: {len(B)} brazos y la pieza tiene {len(N)}: {[b[3] for b in B]}")
        mejor = None
        for p in itertools.permutations(range(len(B))):
            if t == "T":
                v, _, otro = CEDE[n].partition(">"); i = B[p[0]][0]
                if B[p[0]][3] != v or otro and otro not in E_[i][1:3]: continue
            dif = np.array([B[p[k]][2]-math.atan2(S[k][1], S[k][0]) for k in range(len(N))]); g = math.atan2(np.sin(dif).sum(), np.cos(dif).sum())
            e = np.abs(np.angle(np.exp(1j*(dif-g))))
            if mejor is None or (e**2).sum() < mejor[0]: mejor = ((e**2).sum(), g, p, np.degrees(e.max()))
        _, g, p, peor = mejor; G = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]])
        for k in range(len(N)): o = G@np.array(N[k]); sitio[B[p[k]][0], B[p[k]][1]] = (C[n]+o, G@S[k], k)
        piezas.append(dict(nombre=n, tipo=t, pieza=tok, centro=C[n].tolist(), giro=g, entra=(-(G@S[0])).tolist(), desvio=round(float(peor), 1), nodos=[(C[n]+G@np.array(q)).round(3).tolist() for q in N]))
    for i, (via, a, b, _) in enumerate(E_):                         # en las salidas de la ciudad mandan el punto y el rumbo de su calle
        for lado, n in ((0, a), (1, b)):
            if n in SALIDAS: sitio[i, lado] = (np.array(SALIDAS[n]["p"]), np.array(SALIDAS[n]["fuera"]), None); assert (lado == 0) == (SALIDAS[n]["punta"] == "b"), (n, "la carretera va al reves que la calle")
    enl = []
    for i, (via, a, b, _) in enumerate(E_):
        sa, sb = sitio.get((i, 0)), sitio.get((i, 1))
        da, pa = (sa[1], sa[0]) if sa else (u(z1-z0), z0) if a == "zaragoza" else (None, None)
        if sa: T[i][0] = sa[0]                                       # de boca a boca, no de centro a centro: en un tramo corto daria marcha atras
        if sb: T[i][-1] = sb[0]
        q, r, sig = suavizar(T[i], pa, da, sb[0] if sb else None, sb[1] if sb else None, RADIOS.get(via, RADIO))
        enl.append(dict(via=via, de=a if isinstance(a, str) else "corte", a=b if isinstance(b, str) else "corte", nodo_de=sa[2] if sa else None, nodo_a=sb[2] if sb else None, radio=round(float(r), 1), alisado=sig, largo=round(float(np.hypot(*np.diff(q, axis=0).T).sum()), 1), eje=q.round(3).tolist()))
    orientar(piezas, enl)
    return dict(piezas=piezas, enlaces=enl)

if __name__ == "__main__":
    R = montar(); json.dump(R, open("data/red.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(sum(e["largo"] for e in R["enlaces"]), "m;", len(R["piezas"]), "piezas;", len(R["enlaces"]), "tramos")
    for p in R["piezas"]:
        if p["desvio"] > 25: print("brazo torcido", p["nombre"], p["desvio"], "grados")
    for e in R["enlaces"]:
        if e["radio"] < RADIOS.get(e["via"], RADIO): print(f"{e['via']:20} {e['de']} -> {e['a']}: radio {e['radio']:.0f} m, {e['largo']:.0f} m")
    # tramos que no se tocan pero pasan demasiado cerca
    from scipy.spatial import cKDTree
    S = [np.array(e["eje"]) for e in R["enlaces"]]
    for i, j in itertools.combinations(range(len(S)), 2):
        a, b = R["enlaces"][i], R["enlaces"][j]; com = {a["de"], a["a"]} & {b["de"], b["a"]} - {"corte"}; X, Y = S[i], S[j]
        for c in com: X = X[np.hypot(*(X-np.array(CRUCES[c][1:])).T) > 85]; Y = Y[np.hypot(*(Y-np.array(CRUCES[c][1:])).T) > 85]
        if len(X) and len(Y):
            d, k = cKDTree(Y).query(X); m = d.argmin()
            if d[m] < 32: print(f"cerca: {a['via']} {a['de']}-{a['a']} y {b['via']} {b['de']}-{b['a']}: {d[m]:.0f} m en {X[m].round().astype(int).tolist()}, {int((d < 32).sum()*3)} m seguidos")
    for i, s in enumerate(S):
        for p in R["piezas"]:
            if p["nombre"] in (R["enlaces"][i]["de"], R["enlaces"][i]["a"]): continue
            d = np.hypot(*(s-np.array(p["centro"])).T).min()
            if d < 60: print(f"pisa pieza: {R['enlaces'][i]['via']} {R['enlaces'][i]['de']}-{R['enlaces'][i]['a']} a {d:.0f} m de {p['nombre']}")
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.collections import LineCollection
    P, A, _ = _grafo(); fig, ax = plt.subplots(1, 2, figsize=(24, 17))
    for x, lim in zip(ax, ((-50950, -47000, 50300, 45980), (-50700, -49300, 48900, 46600))):
        x.add_collection(LineCollection([(P[a], P[q]) for a in A for q in A[a]], colors="0.75", linewidths=.8))
        for e, s in zip(R["enlaces"], S): x.plot(*s.T, lw=2); x.text(*s[len(s)//2], e["via"], fontsize=7, clip_on=True)
        for p in R["piezas"]:
            for q in p["nodos"]: x.plot(*np.array([p["centro"], q]).T, "k", lw=2.5)
        x.set_xlim(*lim[:2]); x.set_ylim(*lim[2:]); x.set_aspect("equal"); x.grid(alpha=.3)
    fig.tight_layout(); fig.savefig("salida/red.png", dpi=65)
