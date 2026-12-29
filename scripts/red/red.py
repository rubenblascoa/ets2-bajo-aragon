"""Red de la v0.1: cruces elegidos a mano, trazado sacado de OSM. -> data/red.json y salida/red.png
Uso: python scripts/red/red.py"""
import heapq, itertools, json, math, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
sys.path[:0] = ["scripts/red"]
from grafo import grafo
sys.stdout.reconfigure(encoding="utf-8")
# posicion de los nodos de cada pieza, leida de su .ppd (ba11 geometria)
PIEZA = {"T": ("ibe87", [(-18, 0), (0, -18), (0, 18)]), "X": ("ibe85", [(-18, 0), (0, -18), (18, 0), (0, 18)]),
         "R3": ("ibe88", [(0, -36.2), (36.2, 0), (0, 36.2)]), "R4": ("ibe86", [(0, -36.2), (36.2, 0), (0, 36.2), (-36.2, 0)]),
         "G": ("ibe276", [(60.1, -13.8), (-66.7, -13.8)]), "E": ("ibe250", [(11.3, 42.)])}
SALE = {"G": [(1, 0), (-1, 0)], "E": [(0, 1)]}          # rumbo de salida de cada nodo; en los cruces es el del propio brazo
# nombre: tipo, centro. En las T, el primer brazo de BRAZOS es el que acaba (la via que cede el paso)
CRUCES = {
 "acceso_oeste": ("R4", -49785, 48110), "a1415": ("T", -50030, 47512), "te35": ("T", -49945, 47597), "tev7033": ("T", -49819, 47845),
 "te35_tev7033": ("T", -49713, 47413), "te35_tev7032": ("T", -49318, 47185), "a1415_tev1336": ("T", -50209, 47785),
 "poligono_norte": ("R3", -49635, 48053), "avda_zaragoza": ("R3", -49179, 48174), "n232a_n211a": ("R4", -48993, 48204),
 "camino_via": ("R4", -48450, 48195), "n211_n211a": ("T", -48250, 48130), "galan_bergua": ("R3", -48561, 48329), "avda_aragon_norte": ("T", -48708, 48305), "ronda_belchite": ("T", -48870, 48088),
 "a1409_n232a": ("R3", -48812, 48632), "avda_aragon_sur": ("R3", -48738, 48788), "n211a_avda_aragon": ("T", -48703, 48660), "ronda_sur": ("R3", -48698, 48925),
 "acceso_este": ("R3", -48450, 49125), "n232_n211": ("T", -48450, 49228), "a2407_n232": ("T", -48262, 49285), "valdealgorfa": ("R4", -48070, 49375),
 "gasolinera": ("G", -49485, 48081), "las_horcas": ("T", -48270, 49045), "almazara": ("E", -48199, 49108),
 "a2405": ("T", -49840, 48490), "a1408": ("X", -49868, 48690), "a2405_a1409": ("T", -49332, 49145), "castelseras": ("R4", -49165, 49380), "a2407_a1410": ("X", -48673, 49492)}
# (via, desde, hasta, puntos de paso). Un punto (x, z) en vez de un cruce es un extremo cortado
E_ = [("N-232", "zaragoza", "a1415", []), ("N-232", "a1415", "te35", []), ("N-232", "te35", "tev7033", []), ("N-232", "tev7033", "acceso_oeste", []),
 ("N-232", "acceso_oeste", "n232_n211", [(-49240, 48590)]), ("N-232", "n232_n211", "a2407_n232", []), ("N-232", "a2407_n232", "valdealgorfa", []), ("N-232", "valdealgorfa", (-48160, 49545), ((-48066, 49440), (-48095, 49500))), ("N-420", "valdealgorfa", (-47900, 49238), []),
 ("N-232a", "acceso_oeste", "poligono_norte", []), ("N-232a", "poligono_norte", "gasolinera", ()), ("N-232a", "gasolinera", "avda_zaragoza", []), ("N-232a", "avda_zaragoza", "n232a_n211a", []), ("N-232a", "n232a_n211a", "a1409_n232a", []), ("N-232a", "a1409_n232a", "avda_aragon_sur", []), ("N-232a", "avda_aragon_sur", "ronda_sur", []), ("N-232a", "ronda_sur", "acceso_este", ((-48718, 49040), (-48650, 49115))), ("enlace", "acceso_este", "n232_n211", []),
 ("N-211", "n211_n211a", "las_horcas", []), ("N-211", "las_horcas", "acceso_este", []), ("calle", "las_horcas", "almazara", []), ("N-211", "n211_n211a", (-48200, 46930), []), ("N-211a", "camino_via", "n211_n211a", []), ("N-211a", "n232a_n211a", "ronda_belchite", []), ("N-211a", "ronda_belchite", "camino_via", []), ("N-211a", "camino_via", "galan_bergua", []), ("N-211a", "galan_bergua", "n211a_avda_aragon", []),
 ("N-211", "acceso_oeste", "a2405", []), ("N-211", "a2405", "a1408", []), ("N-211", "a1408", (-49815, 49150), []),
 ("Avenida Aragón", "avda_aragon_sur", "n211a_avda_aragon", []), ("Avenida Aragón", "n211a_avda_aragon", "avda_aragon_norte", []), ("Avenida Galán Bergua", "avda_aragon_norte", "galan_bergua", []), ("Ronda Belchite", "avda_aragon_norte", "ronda_belchite", []),
 ("Camino de la Vía", "camino_via", (-48830, 47784), []), ("TE-V-7033", "tev7033", "te35_tev7033", []), ("TE-35", "te35", "te35_tev7033", []), ("TE-35", "te35_tev7033", "te35_tev7032", []), ("TE-V-7032", "te35_tev7032", "n232a_n211a", []), ("TE-V-7032", "te35_tev7032", (-49478, 46840), []),
 ("A-1415", "a1415", "a1415_tev1336", []), ("A-1415", "a1415_tev1336", (-50323, 47977), []), ("TE-V-1336", "a1415_tev1336", "a1408", []), ("A-2405", "a2405", "a2405_a1409", []), ("A-1409", "a1409_n232a", "a2405_a1409", []), ("A-1409", "a2405_a1409", "castelseras", []), ("A-1409", "castelseras", (-48900, 49519), []), ("A-1408", "a1408", "castelseras", []), ("A-1410", "castelseras", "a2407_a1410", []), ("A-1410", "a2407_a1410", "valdealgorfa", []), ("A-2407", "a2407_n232", "a2407_a1410", ((-48270, 49345), (-48400, 49345), (-48490, 49375), (-48570, 49440))), ("A-2407", "a2407_a1410", (-48689, 49560), []),
 # ramales de rotondas reales cuya calle llega en la v0.3
 ("calle", "poligono_norte", (-49625, 47960), []), ("calle", "avda_zaragoza", (-49160, 48270), []), ("calle", "ronda_sur", (-48590, 48930), [])]
CEDE = {"a1415": "A-1415", "te35": "TE-35", "tev7033": "TE-V-7033", "te35_tev7033": "TE-V-7033", "te35_tev7032": "TE-35", "a1415_tev1336": "TE-V-1336", "n211_n211a": "N-211a", "avda_aragon_norte": "Avenida Aragón", "ronda_belchite": "Ronda Belchite", "n211a_avda_aragon": "N-211a", "n232_n211": "enlace", "las_horcas": "calle", "a2407_n232": "A-2407", "a2405": "A-2405", "a2405_a1409": "A-1409>a1409_n232a"}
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
def suavizar(q, a, da, b, db):
    """Prueba varias longitudes de salida recta y se queda con la curva mas abierta."""
    d = np.hypot(*((q[-1] if b is None else b)-(q[0] if a is None else a)))
    if d > 110: return _suavizar(q, a, da, b, db, 30.)
    return max((_suavizar(q, a, da, b, db, d*f) for f in (.08, .15, .22, .3, .38, .45)), key=lambda r: min(r[1], RADIO)-.001*len(r[0]))

def _suavizar(q, a, da, b, db, k0):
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
        mal = np.convolve(R < RADIO*1.05, np.ones(15), "same") > 0; peso[mal] = np.minimum(peso[mal]*1.6, 1e6); pega[1:-1][mal] = np.maximum(pega[1:-1][mal]*.8, 1e-5)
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
            elif e["de"] == p["nombre"] and e["de"] != "zaragoza": c[i, j] = 2
    for i, j in zip(*linear_sum_assignment(c)):
        p, e = piezas[i], enl[j]
        if c[i, j] > 10: raise SystemExit(f"{p['nombre']}: ningun tramo puede llegar a su origen")
        if c[i, j] == 2: e["de"], e["a"], e["nodo_de"], e["nodo_a"], e["eje"] = e["a"], e["de"], e["nodo_a"], e["nodo_de"], e["eje"][::-1]
        p["origen"] = e["nodo_a"]

def montar():
    P, A, rot = grafo(); unir(P, A); Z = json.load(open("data/ruta_escala.json", encoding="utf-8")); z0, z1 = np.array(Z["nodos"][0]), np.array(Z["nodos"][1])
    C = {k: np.array(v[1:], float) for k, v in CRUCES.items()}; T = []
    for via, a, b, paso in E_:
        pa = z0 if a == "zaragoza" else C[a]; pb = C[b] if isinstance(b, str) else np.array(b, float)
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
    enl = []
    for i, (via, a, b, _) in enumerate(E_):
        sa, sb = sitio.get((i, 0)), sitio.get((i, 1))
        da, pa = (sa[1], sa[0]) if sa else (u(z1-z0), z0) if a == "zaragoza" else (None, None)
        q, r, sig = suavizar(T[i], pa, da, sb[0] if sb else None, sb[1] if sb else None)
        enl.append(dict(via=via, de=a, a=b if isinstance(b, str) else "corte", nodo_de=sa[2] if sa else None, nodo_a=sb[2] if sb else None, radio=round(float(r), 1), alisado=sig, largo=round(float(np.hypot(*np.diff(q, axis=0).T).sum()), 1), eje=q.round(3).tolist()))
    orientar(piezas, enl)
    return dict(piezas=piezas, enlaces=enl)

if __name__ == "__main__":
    R = montar(); json.dump(R, open("data/red.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(sum(e["largo"] for e in R["enlaces"]), "m;", len(R["piezas"]), "piezas;", len(R["enlaces"]), "tramos")
    for p in R["piezas"]:
        if p["desvio"] > 25: print("brazo torcido", p["nombre"], p["desvio"], "grados")
    for e in R["enlaces"]:
        if e["radio"] < RADIO : print(f"{e['via']:20} {e['de']} -> {e['a']}: radio {e['radio']:.0f} m, {e['largo']:.0f} m")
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
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    P, A, _ = grafo(); fig, ax = plt.subplots(1, 2, figsize=(24, 17))
    for x, lim in zip(ax, ((-50400, -47850, 49600, 45980), (-49950, -48200, 49320, 47950))):
        for a in A:
            for b in A[a]: x.plot(*np.array([P[a], P[b]]).T, c="0.75", lw=.8)
        for e, s in zip(R["enlaces"], S): x.plot(*s.T, lw=2); x.text(*s[len(s)//2], e["via"], fontsize=7, clip_on=True)
        for p in R["piezas"]:
            for q in p["nodos"]: x.plot(*np.array([p["centro"], q]).T, "k", lw=2.5)
        x.set_xlim(*lim[:2]); x.set_ylim(*lim[2:]); x.set_aspect("equal"); x.grid(alpha=.3)
    fig.tight_layout(); fig.savefig("salida/red.png", dpi=65)
