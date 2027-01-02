"""Alturas de la v0.1: campo de relieve, rasante de cada carretera y losetas de terreno.
Lee data/red.json y data/grande/ign/mdt25.tif. -> salida/relieve.json (nodos y piezas) y salida/relieve.bin (vertices)
Uso: python scripts/red/relieve.py"""
import io, json, math, os, struct, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                # si no, cada proceso abre 32 hilos y se estorban
from concurrent.futures import ProcessPoolExecutor
import numpy as np, tifffile
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
sys.path[:0] = ["scripts/datos", "scripts/red"]
from geo import utm
import usos as US, rio as RI, ciudad as CI
from tramos_geo import ALC, C1, J, K, RF, encoge, r1
from tramos_geo import rad as _rad
import hueco as CM
sys.stdout.reconfigure(encoding="utf-8")
ENLACE = np.array([-50126.4, 45997.4])                  # punto de referencia del desnivel general
P0, Y0 = np.array([-50243.39, 45960.73]), 1.3007812     # donde acaba la autovia cortada de SCS y su altura
DIR0 = np.array([-50108.162, 46079.53])-P0; DIR0 = DIR0/np.hypot(*DIR0); LLANO = P0+DIR0*90; AUTOVIA, BIFURCA = 120., 60.      # rumbo y largo del empalme: autovia ibe6 y bifurcacion ibe13
MEDIA6 = 16.                                            # del eje al borde de ibe6 (14,5 m, medido en la pieza) con su arcen de 1,5 m
GENERAL, FFUERA = .06, .13                              # escala vertical fuera: desnivel general 1:17 (como la horizontal) y cerros 1:8. La ciudad, 1:1
PEND, GALIBO = .06, 6.8                                # pendiente maxima y altura libre + tablero en el paso a distinto nivel
suave = lambda t: (lambda c: c*c*(3-2*c))(np.clip(t, 0, 1))
rad = lambda p: np.minimum(_rad(p), C1+CM.lejos(p))          # el borde del circuito se trata igual que el de la ciudad

# --- campo de relieve -------------------------------------------------------------------------------------------
def _ajuste():
    """lat, lon -> UTM con un polinomio de grado 3 (error por debajo de 5 cm en la zona), para poder usarlo con vectores."""
    la, lo = [a.ravel() for a in np.meshgrid(np.linspace(40.6, 41.5, 12), np.linspace(-.75, .35, 12))]
    M = _pol(la, lo); U = np.array([utm(a, b) for a, b in zip(la, lo)]); c = np.linalg.lstsq(M, U, rcond=None)[0]
    assert np.abs(M@c-U).max() < 1; return c
def _pol(la, lo): a, b = la-41.05, lo+.13; return np.stack([a**i*b**j for i in range(4) for j in range(4-i)], -1)
CU = _ajuste()
SIL = json.load(open("data/silencio.json", encoding="utf-8")); MONTE = (.07, .07); PENDS = {"A-1702": .09, "A-2403": .09}      # Ruta del Silencio: lo que se suma alli a GENERAL y a FFUERA, y sus rampas
def al_sur(p, z0, z1):
    """1 en la zona de la Ruta del Silencio, 0 en el resto; entra poco a poco entre z0 y z1, y antes de la A-1409."""
    return suave((p[..., 1]-z0)/(z1-z0))*suave((-49900-p[..., 0])/300)
def a_real(p):
    """Posicion en el juego -> UTM y metros reales por metro de juego."""
    p = p-np.array(SIL["mueve"])*al_sur(p, *SIL["z"])[..., None]      # la ruta va corrida hacia el sur (decision 041), y su terreno con ella
    d = p-ALC; n = np.hypot(d[..., 0], d[..., 1])+1e-9
    c1 = r1(d); r = encoge(n, c1); q = ALC+d*(r/n)[..., None]
    a, b = J["a"], J["b"]; X, Z = q[..., 0]-J["tx"], q[..., 1]-J["tz"]; D = a*a+b*b
    x, z = (a*X+b*Z)/D, (a*Z-b*X)/D
    return _pol(-z/111.2, x/(111.32*K))@CU, n-c1+C1               # la distancia, contada desde el borde de la ciudad
def _filtros():
    """Modelo del terreno filtrado: dentro 25 m; fuera 125 m reales, unos 6 de juego; desnivel general 1,5 km. Se guarda porque tarda, y se rehace si cambia el original."""
    f = "data/grande/ign/mdt25.tif"; e = os.stat(f); c = f"salida/mdt_{e.st_size}_{int(e.st_mtime)}.npy"
    if not os.path.exists(c):
        T = tifffile.imread(f).astype(np.float32); T[T < -100] = 200; t = f"{c}.{os.getpid()}.npy"
        np.save(t, np.stack([gaussian_filter(T, s) for s in (1., 5., 60.)])); os.replace(t, c)
    return np.load(c, mmap_mode="r")
TF, TG, TL = _filtros()
def campo(p, ciudad=True):
    p = np.asarray(p, float)
    if p.ndim == 1: return campo(p[None], ciudad)[0]
    U, n = a_real(p); rc = [(4570000-U[..., 1])/25-.5, (U[..., 0]-700000)/25-.5]
    h = map_coordinates(TG, rc, order=1, mode="nearest"); g = map_coordinates(TL, rc, order=1, mode="nearest")
    y = Y0+((g-GENLACE)*GENERAL+(h-g)*FFUERA)*suave((np.hypot(*(p-LLANO).T).T-190)/500)        # junto al enlace, llano y a la altura de SCS
    w = al_sur(p, 49450., 50000.); y = y+((g-GGARGALLO)*MONTE[0]+(h-g)*MONTE[1])*w
    if not ciudad: return y
    y = y+CI.en_borde(p, SALTO)*(1-suave((n-C1)/(RF-C1)))       # en el borde de la ciudad, su altura real; la diferencia se reparte hacia fuera
    hr, w = CM.real(p); y = np.where(w > 0, y*(1-w)+(hr-CI.BAJA)*w, y)      # alrededor del circuito, sus alturas reales
    return np.where(n < C1, CI.alt(p)-CI.BAJA, y)
_u, _n = a_real(ENLACE[None]); GENLACE = float(map_coordinates(TL, [(4570000-_u[:, 1])/25, (_u[:, 0]-700000)/25], order=1)[0])
_u, _n = a_real((np.array(SIL["gargallo_ejulve"][0])+SIL["mueve"])[None]); GGARGALLO = float(map_coordinates(TL, [(4570000-_u[:, 1])/25, (_u[:, 0]-700000)/25], order=1)[0])
SALTO = CI.alt(CI.BORDE)-CI.BAJA-campo(CI.BORDE, False)

# --- rasantes ---------------------------------------------------------------------------------------------------
def rasante(eje, ya, yb, fijo, PEND=PEND):
    """Perfil suave con extremos a nivel (los cruces son llanos) y pendiente bajo PEND. fijo: [(indice, altura)]."""
    n = len(eje); g = campo(eje); s = np.r_[0, np.cumsum(np.hypot(*np.diff(eje, axis=0).T))]; H = s[-1]/(n-1)
    if PEND > .07:                                                 # montaña: el perfil mas parecido al real que no pasa de la pendiente, y luego alisado
        from scipy.optimize import lsq_linear
        m = max(8, n//4); sm = np.linspace(0, s[-1], m); gm = np.interp(sm, s, gaussian_filter(g, 6.)); w = np.ones(m); paso = sm[1]
        for k, y in ((0, ya), (-1, yb)):
            if y is not None: gm[k] = y; w[k] = 1e4
        A = np.c_[np.ones(m), np.tril(np.full((m, m-1), paso), -1)]; q = np.full(m-1, PEND*.95); q[:2] = q[-2:] = 1e-6; v = lsq_linear(A*w[:, None], gm*w, (np.r_[-1e4, -q], np.r_[1e4, q])).x      # los dos extremos, a nivel: ahi empiezan los cruces
        g = gaussian_filter(np.pad(np.interp(s, sm, A@v), 12, mode="edge"), 3.)[12:-12]; g += np.interp(s, [0, 40, s[-1]-40, s[-1]], [0 if ya is None else ya-g[0], 0, 0, 0 if yb is None else yb-g[-1]]); return g, np.abs(np.diff(g)).max()/H
    D = sp.diags([1., -2., 1.], [0, 1, 2], shape=(n-2, n)).tocsr(); P = np.full(n, 1.); t = g.copy()
    for k in range(4):
        if ya is not None: t[k] = ya; P[k] = 1e7
        if yb is not None: t[-1-k] = yb; P[-1-k] = 1e7
    for i, y in fijo: P[i], t[i] = 3e4, y
    for lam in 10.**np.arange(3, 8.1, .5):
        y = spsolve((sp.diags(P)+lam*D.T@D).tocsc(), P*t); m = np.abs(np.diff(y)).max()/H
        if m <= PEND: break
        P = np.where(P == 1., 1., P)
    return y, m

def resolver(R):
    E = R["enlaces"]; X = [np.array(e["eje"]) for e in E]; C = {p["nombre"]: p for p in R["piezas"]}
    h = {k: float(campo(np.array([p["centro"], *p["nodos"]])).mean()) for k, p in C.items()}; h0 = dict(h); FIJA = {k: v["y"] for k, v in CI.SALIDAS.items()}; h.update(FIJA)
    iv = ia = -1; jv = ja = 0                                      # el paso de la variante sobre la A-1409 queda dentro de la ciudad
    for _ in range(400):                                           # desniveles entre cruces que no caben en la pendiente: se reparten
        peor = 0
        for e in E:
            a, b = h.get(e["de"], Y0 if e["de"] == "zaragoza" else None), h.get(e["a"])
            if a is None or b is None: continue
            x = abs(b-a)-PENDS.get(e["via"], PEND)*.6*max(e["largo"]-24, 1)
            if x > .01:
                peor = max(peor, x); q = (e["de"] in h and e["de"] not in FIJA)+(e["a"] in h and e["a"] not in FIJA); v = math.copysign(x/max(q, 1), b-a)      # las salidas de la ciudad no se mueven
                if e["de"] in h and e["de"] not in FIJA: h[e["de"]] += v
                if e["a"] in h and e["a"] not in FIJA: h[e["a"]] -= v
        if peor < .02: break
    Y = []
    for i, e in enumerate(E):
        f = []
        y, m = rasante(X[i], Y0 if e["de"] == "zaragoza" else h.get(e["de"]), h.get(e["a"]), f, PENDS.get(e["via"], PEND)); Y.append(y); e["pendiente"] = round(float(m), 4)
    G = RI.rio(R); puentes = []                                    # rio: el agua baja siempre hacia el este y pasa 5 m por debajo de cada puente
    w = CI.niveles(G); d = np.hypot(*(G-ALC).T)                    # el agua: los escalones reales dentro de la ciudad, y sus dos extremos hacia fuera
    for i, x in enumerate(X):
        for j, k in RI.corte(x, G): puentes.append((i, j))
        if "s_morella" in (E[i]["de"], E[i]["a"]):                 # el puente de la N-211 sobre el rio empieza en la ciudad: sigue 100 m fuera
            m = [15, 25, 35]; puentes += [(i, j if E[i]["de"] == "s_morella" else len(x)-1-j) for j in m]
    print("rio:", len(np.unique(w)), "niveles, de", round(float(w[0]), 1), "a", round(float(w[-1]), 1), "m;", len(puentes), "puentes fuera")
    global RIO
    RIO = dict(eje=G, t=cKDTree(G), y=w, puentes=puentes)
    return X, Y, h, h0, dict(variante=iv, a1409=ia, jv=jv, ja=ja, libre=0.)

# --- losetas de terreno -----------------------------------------------------------------------------------------
MEDIA = 6.25                                                       # del eje al borde de ibe14 con su arcen de 1,5 m
FILAS = [0, 1, 2, 3, 5, 11, 17, 27, 37, 47, 67, 107, 157, 207]     # como reparte el editor el ancho de una franja
def mezcla(p, inc, d0, tr=None):
    """Suelos de un punto: uso real + tierra en las cuestas + grava irregular junto al asfalto + suelo de ciudad en las parcelas edificadas."""
    U, n = a_real(p); W = US.pesos(U, p, 0*n); r = US.ruido(p, 3.1)
    c = np.clip((.965-inc)/.06, 0, 1)*.9; g = np.clip(1.1-(d0-MEDIA)/5+.35*r, 0, 1)*.75; u = 0*c
    if PLANTAS is not None: u = (1-c)*suave(1.45-PLANTAS.query(p.reshape(-1, 2))[0].reshape(d0.shape)/22+.15*r)
    sil = al_sur(p, *SIL["z"]); c = c*(1-sil)+np.clip((.90-inc)/.07+.25*r, 0, 1)*.9*sil; k = (1-c)*(1-g)*(1-u);      # en la sierra, roca solo en lo muy empinado
    W[..., US.TIERRA] += c*(1-u)*(1-sil); W[..., US.ROCA] += c*(1-u)*sil; fr = suave((25-d0)/7+.2*r)                                       # delante de las fachadas, asfalto; detras, grava
    W[..., US.URBANO] += g*(1-c)*(1-u)+u*(1-fr); W[..., US.ASFALTO] += u*fr
    dr = RIO["t"].query(p.reshape(-1, 2))[0].reshape(d0.shape); o = suave((20-dr)/5)*(d0 > 9); W *= (1-o)[..., None]; W[..., US.RIBERA] += o     # orillas con cañas
    lejos = suave((d0-15)/4)*(1-c); h = (np.floor(p[..., 0]/17).astype(np.int64)*73856093 ^ np.floor(p[..., 1]/13).astype(np.int64)*19349663) % 100      # detras de las casas: patios, huertos y solares
    for cl, m in ((US.TIERRA, h < 34), (US.HIERBA, (h >= 34) & (h < 52)), (US.PASTO, (h >= 52) & (h < 70))):
        q = (W[..., US.URBANO]+W[..., US.ASFALTO])*lejos*m; W[..., US.URBANO] *= 1-lejos*m; W[..., US.ASFALTO] *= 1-lejos*m; W[..., cl] += q
    return W
VES = json.load(open("data/tramo_vestido.json", encoding="utf-8")); ACERA = {tuple(t) for t in VES["acera"]}
def _puntos(q): a, b, c, d = np.array(q); return np.array([a+(b-a)*u+(d-a)*v for u in np.linspace(0, 1, 7) for v in np.linspace(0, 1, 7)])
LEJOS = np.array([[1e7, 1e7]]); CASTILLO = LEJOS[0]                 # el castillo va dentro de la ciudad
PL = [_puntos(b["planta"] if b["s"] >= 0 else np.mean(b["planta"], 0)+(np.array(b["planta"])-np.mean(b["planta"], 0))*1.15) for b in VES["edificios"]]; CASAS = [_puntos(c) if len(c) == 4 else np.vstack([c, np.mean(c, 0)[None], (np.array(c)+np.mean(c, 0))/2]) for c in json.load(open("data/silencio_casas.json"))] if os.path.exists("data/silencio_casas.json") else []      # pueblos de la Ruta (scripts/silencio)
PLANTAS = cKDTree(np.vstack([LEJOS, *CASAS, *[q for q, b in zip(PL, VES["edificios"]) if b["s"] >= 0]]))
CERRO = 9.                                                         # el cerro del castillo, 9 m mas alto que a escala 1:2, para que se vea por encima de los tejados (decision 022)
RIO = None; CAUCE, PUENTE = 8., 30.                                # medio ancho del agua y media luz de los puentes
class Suelo:
    """Altura del terreno en cualquier punto: cerca de la carretera va a su cota y se funde con el relieve."""
    def __init__(s, X, Y, R, paso):
        P, Hh, An = [], [], []
        for i, (x, y) in enumerate(zip(X, Y)):
            ok = np.ones(len(x), bool)
            if i == paso["variante"]: ok = np.hypot(*(x-X[paso["a1409"]][paso["ja"]]).T) > 21     # bajo el tablero manda la carretera de abajo
            for ii, j in RIO["puentes"]:
                if ii == i: ok &= np.hypot(*(x-x[j]).T) > PUENTE-2           # bajo los puentes del rio manda el cauce
            P.append(x[ok]); Hh.append(y[ok]); An.append(np.full(ok.sum(), 0.))
        for p in R["piezas"]:
            c = np.array(p["centro"]); y = R["alturas"][p["nombre"]]; g = p["giro"]; G = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]])
            m = {"G": (-68, 62, -20, 42), "E": (-62, 62, -62, 44)}.get(p["tipo"])
            if m: q = np.stack(np.meshgrid(np.arange(m[0], m[1]+1, 5.), np.arange(m[2], m[3]+1, 5.)), -1).reshape(-1, 2)@G.T+c
            else:
                q = np.vstack([c+(np.array(n)-c)*t for n in p["nodos"] for t in np.linspace(0, 1, 13)[:, None]])
                if p["tipo"][0] == "R": a = np.linspace(0, 2*math.pi, 73)[:-1]; q = np.vstack([q, *[c+k*np.c_[np.cos(a), np.sin(a)] for k in (8, 14, 20, 26)]])
            P.append(q); Hh.append(np.full(len(q), y)); An.append(np.full(len(q), 1.))
        for t in np.arange(0, AUTOVIA+BIFURCA+.1, 2.):                # empalme de Zaragoza: puntos a 6,25 m del borde, que se va estrechando
            b = MEDIA6-MEDIA-(MEDIA6-MEDIA)*max(0, t-AUTOVIA)/BIFURCA; q = P0+DIR0*t+np.array([-DIR0[1], DIR0[0]])*np.linspace(-b, b, 5)[:, None]
            P.append(q); Hh.append(np.full(5, Y0)); An.append(np.full(5, 1. if t > AUTOVIA-6 else 0.))
        s.ct = cKDTree(np.vstack([q for q, a in zip(P, An) if a[0] == 1]))      # solo cruces
        R["alt_ed"] = []
        ej, yj = np.vstack(X), np.concatenate(Y); arb = cKDTree(ej)
        for q, b in zip(PL, VES["edificios"]):                        # cada edificio, a la cota de su calle; el castillo, a la de su cerro
            dq, kq = arb.query(q); y = float(yj[kq[dq.argmin()]]) if b["s"] >= 0 else float(np.percentile(campo(q), 60))+CERRO
            if b.get("casco"): w = float(suave((dq.min()-16)/50)); y = y*(1-w)+float(np.median(campo(q)))*w      # lejos de la carretera, a la cota de su ladera
            R["alt_ed"].append(y); P.append(q); Hh.append(np.full(len(q), y+.14)); An.append(np.full(len(q), 1.))
        s.P, s.H, s.pz = np.vstack(P), np.concatenate(Hh), np.concatenate(An); s.t = cKDTree(s.P)
        v = s.pz == 0; s.vt, s.vh = cKDTree(s.P[v]), s.H[v]           # solo calzadas, para el tope del talud
    def __call__(s, p, hundir=True):
        p = np.asarray(p, float); f = p.reshape(-1, 2); g = campo(f); d, k = s.t.query(f, k=20, distance_upper_bound=260)
        ok = np.isfinite(d); w = np.where(ok, 1/np.maximum(d, .5)**4, 0); k = np.where(ok, k, 0); S = w.sum(1)
        y = np.where(S > 0, (w*s.H[k]).sum(1)/np.maximum(S, 1e-30), g); z = (w*s.pz[k]).sum(1)/np.maximum(S, 1e-30); d0 = np.where(ok[:, 0], d[:, 0], 1e9)
        an = np.clip(3.2*np.abs(y-g), 22, 200); an = an+(np.minimum(an, 8)-an)*(1-suave((rad(f)-C1-5)/70)); h = y+(g-y)*suave((d0-MEDIA-4-8*z)/an)
        dv, kv = s.vt.query(f, k=6); h = np.minimum(h, (s.vh[kv]+.02+np.maximum(dv-MEDIA-9, 0)*(3.2-1.2*suave((np.hypot(*(f-CASTILLO).T)-60)/30))[:, None]).min(1))      # ninguna explanada ni ladera pasa de este talud junto a una calzada
        dr, kr = RIO["t"].query(f); orilla = RIO["y"][kr]-1.6+np.maximum(dr-CAUCE, 0)*.55; cw = suave((np.minimum(dv[:, 0], s.ct.query(f)[0]-5)-7)/6)      # la orilla no se come ni la calzada ni el borde de un cruce
        h = np.where(dr < 60, np.minimum(h, orilla)*cw+h*(1-cw), h)
        if hundir: z = np.where(s.ct.query(f)[0] < 16, np.clip(3*z, 0, 1), z); h = h-(.75*(1-z)+.14*z)*(1-suave((d0-(MEDIA+5.5))/5))
        return h.reshape(p.shape[:-1]), d0.reshape(p.shape[:-1])
def normales(H, p, hundir=True):
    e = 1.5; a = lambda dx, dz: H(p+np.array([dx, dz]), hundir)[0]
    n = np.stack([a(-e, 0)-a(e, 0), np.full(p.shape[:-1], 2*e), a(0, -e)-a(0, e)], -1); return n/np.linalg.norm(n, axis=-1, keepdims=True)

def trocear(X, Y, R, H, paso, borde_=None, puentes=None, solo=None):
    """Cada tramo en carreteras de 32 a 43 m (el juego pone una columna de terreno cada 15 m) con su franja de cuneta."""
    sal = []; puentes = RIO["puentes"] if puentes is None else puentes
    for i, (x, y) in enumerate(zip(X, Y)):
        if solo is not None and i != solo: continue
        e = R["enlaces"][i]; ac = (e["de"], e["a"]) in ACERA; media = borde_ or (8.25 if ac else MEDIA)
        s = np.r_[0, np.cumsum(np.sqrt((np.diff(x, axis=0)**2).sum(1)+np.diff(y)**2))]; L = s[-1]; cortes = [0, L]
        if i == paso["variante"]: j = s[paso["jv"]]; cortes = [0, j-24, j+24, L]
        for ii, jj in puentes:
            if ii == i: cortes = sorted(cortes+[max(s[jj]-PUENTE, 0), min(s[jj]+PUENTE, L)])
        cortes = [c for k, c in enumerate(cortes) if k == 0 or c-cortes[k-1] > 9 or c == L]; t = [0.]
        for a, b in zip(cortes, cortes[1:]):
            n = max(1, round((b-a)/38))
            while (b-a)/n > 44 or .97 < ((b-a)/n/15) % 1 or ((b-a)/n/15) % 1 < .03: n += 1
            t += list(a+(b-a)*np.arange(1, n+1)/n)
        en = lambda q: np.stack([np.interp(q, s, x[:, 0]), np.interp(q, s, y), np.interp(q, s, x[:, 1])], -1)
        T3 = np.gradient(np.c_[x[:, 0], y, x[:, 1]], s, axis=0); ta = lambda q: (lambda v: v/np.linalg.norm(v, axis=-1, keepdims=True))(np.stack([np.interp(q, s, T3[:, k]) for k in range(3)], -1))
        N = en(np.array(t)); D = ta(np.array(t)); tr = []
        for a, b in zip(t, t[1:]):
            aire = i == paso["variante"] and abs((a+b)/2-s[paso["jv"]]) < 24 or any(ii == i and abs((a+b)/2-s[jj]) < PUENTE for ii, jj in puentes); q = np.linspace(a, b, int((b-a)/15)+2); c, d = en(q), ta(q); f = {}
            if not aire:
                for lado, sg in (("der", 1), ("izq", -1)):
                    lat = np.stack([-d[:, 2], d[:, 0]], -1)*sg/np.hypot(d[:, 0], d[:, 2])[:, None]; w = np.array(FILAS[1:7])
                    p = c[:, None, [0, 2]]+lat[:, None]*(media+w)[None, :, None]; h, _ = H(p, False); borde = c[:, None, 1]+(.07 if ac else -.06-.05*w[None])
                    m = np.array([1, .9, .75, .4, 0, 0])[None]; z = borde*m+h*(1-m); z[:, 4] += .03; z[:, 5] -= .9
                    v = np.stack([p[..., 0], z, p[..., 1]], -1)-c[0]; f[lado] = v.round(3).tolist(); nn = normales(H, p, False); f["n"+lado] = nn.round(3).tolist()
                    wm = media+(w+np.r_[0, w[:-1]])/2; pm = (c[:-1, None, [0, 2]]+c[1:, None, [0, 2]])/2+(lat[:-1, None]+lat[1:, None])/2*wm[None, :, None]; W = mezcla(pm, (nn[:-1, :, 1]+nn[1:, :, 1])/2, np.broadcast_to(wm-media+MEDIA, pm.shape[:2]))
                    f["m"+lado] = np.stack(US.cuadros(W), -1).transpose(1, 0, 2).reshape(-1, 3).tolist(); f["v"+lado] = int(W[..., :10].sum((0, 1)).argmax())
            tr.append(dict(largo=float(b-a), aire=bool(aire), **f))
        sal.append(dict(nodos=N.round(4).tolist(), rumbos=D.round(6).tolist(), trozos=tr))
    return sal

def bajo_scs(p):
    """Techo del terreno propio junto a lo que ya tiene SCS (carreteras, cruces, edificios) y distancia a ello: por debajo a menos de 70 m, y sube poco a poco."""
    f = p.reshape(-1, 2); techo, dist = np.full(len(f), 1e9), np.full(len(f), 1e9)
    for i, k in enumerate(OCUPA.query_ball_point(f, 250)):
        if k: d = np.hypot(*(OCUPA.data[k]-f[i]).T); techo[i] = (OCUPA_Y[k]-3+np.maximum(0, d-70)*.35).min(); dist[i] = d.min()
    return techo.reshape(p.shape[:-1]), dist.reshape(p.shape[:-1])

def paisaje(H, X, R):
    """Tendido electrico junto a las nacionales, masias, ruinas y pacas. El tipo de cosa es el real de la zona (inventario); el sitio exacto, inventado (decision 021)."""
    g = np.random.default_rng(232); lin, obj = [], []; masia = ["ibe_0u004", "ibe_11009", "ibe_0u007", "ibe_1l013", "ibe_1l015"]
    for e, x in zip(R["enlaces"], X):
        if e["via"] in ("calle",) or e["via"][0] not in "NAT" or e["via"].startswith("Av") or e["via"].endswith("a"): continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(x, axis=0).T))]; en = lambda t: np.stack([np.interp(t, s, x[:, k]) for k in (0, 1)], -1); no = lambda t: (lambda d: np.stack([-d[:, 1], d[:, 0]], -1)/np.hypot(*d.T)[:, None])(en(t+2)-en(t-2))
        if e["via"][0] == "N" and s[-1] > 400:                     # linea de media tension a 34 m; se corta donde pisaria otra carretera
            t = np.arange(60, s[-1]-60, 55.); p = en(t)-no(t)*34; h, d = H(p); ok = (d > 26) & (CM.lejos(p) > 15) & (OCUPA.query(p)[0] > 40) & (PLANTAS.query(p)[0] > 45); q = []
            for a, b, o in [*zip(p, h, ok), (None, None, False)]:
                if o: q.append([round(float(a[0]), 2), round(float(b), 2), round(float(a[1]), 2)])
                else:
                    if len(q) > 2: lin.append(q)
                    q = []
        for t in np.arange(90, s[-1]-60, 130.):                    # cada 130 m, algo a un lado
            t = np.array([t+g.uniform(-30, 30)]); la = g.choice([-1, 1]); sep = g.uniform(38, 75); p = en(t)+no(t)*la*sep; h, d = H(p); z = np.array([[-10, -10], [10, -10], [10, 10], [-10, 10]])+p; hz = H(z)[0]
            if d[0] < 32 or CM.lejos(p)[0] < 15 or np.ptp(hz) > 2.2 or OCUPA.query(p)[0][0] < 45 or PLANTAS.query(p)[0][0] < 50 or VIAS.query(p)[0][0] < 40 or any(math.hypot(o[1]-p[0, 0], o[3]-p[0, 1]) < 60 for o in obj): continue
            m = g.choice(masia) if g.random() < .45 else g.choice(["381", "382"]); obj.append([str(m), round(float(p[0, 0]), 2), round(float(hz.min()), 2), round(float(p[0, 1]), 2), round(float(g.uniform(0, 6.28)), 2)])
    json.dump(dict(tendidos=lin, objetos=obj, agua=[[round(float(v), 2) for v in (a[0], y, a[1])] for a, y in zip(RIO["eje"][::4], RIO["y"][::4]) if rad(a) > C1-20]), open("salida/paisaje.json", "w")); print("paisaje:", len(lin), "tendidos y", len(obj), "objetos")

CTX = {}
def preparar(ctx, glob):
    """En cada proceso: lo calculado por el principal."""
    CTX.update(ctx); globals().update(glob)
def un_tramo(i): return trocear(*CTX["red"], solo=i)[0]
def altura_malla(P, trozos):
    """Altura de la malla de losetas (la mas alta) en cada punto."""
    y = np.full(len(P), -1000.)
    for x, z, L, paso, lat, h in trozos:
        k = np.flatnonzero((P[:, 0] >= x+lat[0]) & (P[:, 0] <= x+lat[-1]) & (P[:, 1] <= z) & (P[:, 1] >= z-L))
        if not len(k): continue
        f = (z-P[k, 1])/paso; i = np.minimum(f.astype(int), h.shape[0]-2); f = f-i; u = P[k, 0]-x; j = np.clip(np.searchsorted(lat, u)-1, 0, len(lat)-2); g = (u-lat[j])/(lat[j+1]-lat[j])
        y[k] = np.maximum(y[k], (h[i, j]*(1-g)+h[i, j+1]*g)*(1-f)+(h[i+1, j]*(1-g)+h[i+1, j+1]*g)*f)
    return y
def coser(tramos, trozos):
    """El borde de fuera de cada cuneta baja hasta quedar 5 cm por debajo de la malla: sin escalon abierto."""
    n = 0
    for t in tramos:
        for r, o in zip(t["trozos"], np.array(t["nodos"])):
            for l in ("der", "izq"):
                if r["aire"]: continue
                q = np.array([c[5] for c in r[l]])+o; y = altura_malla(q[:, [0, 2]], trozos)-.05
                for c, v, a in zip(r[l], y, q[:, 1]):
                    if -900 < v < a: c[5][1] = round(float(v-o[1]), 3); n += a-v > .1
    print("cunetas bajadas hasta el terreno:", n, "vertices")

def una(g):
    """Vertices, normales, suelos y plantas de una loseta. H, scs, corte, cerca y medio llegan por CTX."""
    H, scs, corte, cerca, medio = (CTX[k] for k in ("H", "scs", "corte", "cerca", "medio"))
    x, z, L, paso, nf, i, j, hund = g; out = io.BytesIO()
    lat = np.array([-v for v in FILAS[nf:0:-1]]+FILAS[:nf+1], float); nc = int(L/paso); al = np.arange(nc+1)*paso
    p = np.stack(np.broadcast_arrays(x+lat[None], z-al[:, None]), -1); h, dd0 = H(p); dd0 = np.minimum(dd0, CM.lejos(p)+60); n = normales(H, p)
    ds = np.full(h.shape, 1e9)
    if hund:
        techo, ds = bajo_scs(p); h = np.minimum(h-hund*(1-suave((dd0-380)/160)), techo)
    elif paso == 4:                                            # al lado de una loseta gruesa, el borde sigue su recta
        for col, di in ((0, -1), (-1, 1)):
            if 0 <= i+di < cerca.shape[0] and medio[i+di, j] and not cerca[i+di, j]: h[:, col] = np.interp(al, al[::4], h[::4, col])
    if not hund and x < -51990: techo, ds = bajo_scs(p); h = np.where(CM.lejos(p) > 0, np.minimum(h, techo), h)      # al oeste del circuito hay carreteras de SCS
    s0 = (p-P0)@DIR0; h = h-1.2*(1-suave((scs.query(p)[0]-250)/60))      # por debajo del terreno ancho de SCS...
    dc = corte.query(p)[0]; h = np.minimum(h, Y0+np.maximum(0, dc-257)*.35+np.maximum(0, s0)*.35); h = h-(1-suave((dc-250)/60))*(.1*suave((12-s0)/8)+1.1*suave((-s0-4)/16)); nr = rad(p); h = h-np.where(nr < C1+10, 9., 0.) if paso == 32 else h-np.where(nr < C1+1, .1, 0.)-np.maximum(0, C1-4-nr)*.8; inc = n[..., 1]; o = np.array([x, h[0, nf], z])
    v = np.concatenate([np.stack([p[..., 0], h, p[..., 1]], -1)-o, n], -1).astype("<f4")
    out.write(struct.pack("<4f4i", x, h[0, nf], z, h[-1, nf], int(L), paso, nf, nc))
    for lado in (v[:, nf:], v[:, nf::-1]): out.write(lado.tobytes())
    ic = (inc[:-1, :-1]+inc[1:, 1:]+inc[1:, :-1]+inc[:-1, 1:])/4; m4 = lambda q: (q[:-1, :-1]+q[1:, 1:]+q[1:, :-1]+q[:-1, 1:])/4
    W = mezcla(m4(p), ic, m4(dd0)); a, b, op = US.cuadros(W); mm = m4(dd0); media_diag = np.hypot(paso, np.abs(np.diff(lat)))[None]/2; via = VIAS.query(m4(p))[0] < media_diag+7; cl = W[..., :10].argmax(-1)
    for f0 in (0, 1):                                              # vegetacion: la de la clase que mas ocupa en cada mitad; en el resto de cuadros, ninguna
        k = slice(nf, None) if f0 == 0 else slice(nf-1, None, -1); c = cl[:, k]; cu = np.bincount(c.ravel(), minlength=12)*np.array([bool(v) for _, v in US.CLASES]); cv = int(cu.argmax())
        no = (np.hypot(*(m4(p)-CASTILLO).transpose(2, 0, 1))[:, k] < 75) | (c != cv) | (mm[:, k] < MEDIA+8) | (PLANTAS.query(m4(p))[0][:, k] < 30) | (RIO["t"].query(m4(p))[0][:, k] < CAUCE+1.5) | (W[:, k][..., [US.URBANO, US.ASFALTO]].sum(-1) > .3) | (m4(ds)[:, k] < 150) | ((paso == 32) & (mm[:, k] < 470)) | via[:, k] | (rad(m4(p))[:, k] < C1+8)
        out.write(np.stack([a[:, k], b[:, k], op[:, k] | (no.astype("u1") << 7)], -1).tobytes()); out.write(struct.pack("<B", cv if cu[cv] else 255))
    return out.getvalue(), v.shape[0]*v.shape[1]

def losetas(H, scs, corte, x0, x1, z0, z1):
    """Cuadricula de losetas de 94 x 64 m: vertices cada 4 m junto a la carretera y cada 16 mas lejos; alrededor, grandes de 414 x 256."""
    r = FILAS[:10]; lat = np.array([-v for v in r[:0:-1]]+r, float); G = []; X, Z = np.meshgrid(np.arange(x0, x1, 94.), np.arange(z1, z0, -64.), indexing="ij")
    c = np.stack([X, Z-32], -1); q = np.stack(np.meshgrid([-47, -23, 0, 23, 47], [-32, -16, 0, 16, 32], indexing="ij"), -1).reshape(-1, 2); d = np.minimum(H.t.query(c[:, :, None]+q)[0], CM.lejos(c[:, :, None]+q)+60).min(2)
    rr = RIO["t"].query(c[:, :, None]+q)[0].min(2); cerca, medio = (d < 95) | (rr < 40) & (d < 420), d < 420
    rc = rad(c[:, :, None]+q); dentro = rc.max(2) < C1-8; anillo = (rc.min(2) < C1+45) & ~dentro      # dentro de la ciudad, nada de fuera; en su borde, losetas finas
    cerca, medio = (cerca | anillo) & ~dentro, (medio | anillo) & ~dentro
    for i, j in np.argwhere(medio & ((X > -51990) | (CM.lejos(c) < 900))): G.append((X[i, j], Z[i, j], 64., 4 if cerca[i, j] else 16, 9, i, j, 0.))
    XX, ZZ = np.meshgrid(np.arange(-51985.-414*5, x1+1656, 414.), np.arange(z1+1536, z0-1300, -256.), indexing="ij"); cc = np.stack([XX, ZZ-128], -1)
    qq = np.stack(np.meshgrid(np.linspace(-207, 207, 7), np.linspace(-128, 128, 5), indexing="ij"), -1).reshape(-1, 2); dd = np.minimum(H.t.query(cc[:, :, None]+qq)[0], CM.lejos(cc[:, :, None]+qq)+60)
    for i, j in np.argwhere((dd.min(2) < 1500) & (dd.max(2) > 360) & ((XX > -51990) | (CM.lejos(cc) < 900)) & (ZZ < 51990)):      # sin salirse de los 4 sectores del mod: la primera columna, pegada al limite, tapa 200 m mas alla
        G.append((XX[i, j], ZZ[i, j], 256., 32, 13, -1, -1, 5.))
    fondo = lambda g: rad(np.stack(np.meshgrid(np.linspace(-207, 207, 9), np.linspace(-256, 0, 7), indexing="ij"), -1).reshape(-1, 2)+[g[0], g[1]]).max() > C1-8
    libre = lambda g: g[0] > -51990 or g[3] == 32 or OCUPA.query(np.stack(np.meshgrid(np.linspace(-47, 47, 5), np.linspace(-64, 0, 4), indexing="ij"), -1).reshape(-1, 2)+[g[0], g[1]])[0].max() > 110
    lejos = lambda g: libre(g) and g[3] != 32 or g[3] == 32 and fondo(g) and OCUPA.query(np.stack(np.meshgrid(np.linspace(-207, 207, 9), np.linspace(-256, 0, 7), indexing="ij"), -1).reshape(-1, 2)+[g[0], g[1]])[0].max() > 110
    n0 = len(G); G = [g for g in G if lejos(g)]; print("losetas grandes quitadas por estar dentro de lo de SCS:", n0-len(G))
    out = open("salida/relieve.bin", "wb"); out.write(struct.pack("<i", len(G))); nv = 0
    with ProcessPoolExecutor(int(os.environ.get("BA11_PROCESOS", 5)), initializer=preparar, initargs=(dict(H=H, scs=scs, corte=corte, cerca=cerca, medio=medio), dict(RIO=RIO, OCUPA=OCUPA, OCUPA_Y=OCUPA_Y, VIAS=VIAS))) as h_:      # no dependen unas de otras; se escriben en su orden
        for trozo, k in h_.map(una, G, chunksize=24): out.write(trozo); nv += k
    out.close(); print(f"losetas: {sum(g[3] == 4 for g in G)} finas, {sum(g[3] == 16 for g in G)} medias, {sum(g[3] == 32 for g in G)} grandes; {nv} vertices")

if __name__ == "__main__":
    R = json.load(open("data/red.json", encoding="utf-8")); X, Y, h, h0, paso = resolver(R); R["alturas"] = h
    print("cruces movidos mas de 3 m respecto al relieve:", {k: round(h[k]-h0[k], 1) for k in h0 if abs(h[k]-h0[k]) > 3})
    print("pendiente maxima:", sorted(((e["pendiente"], e["via"], e["de"], e["a"]) for e in R["enlaces"]), reverse=True)[:4]); print("paso a distinto nivel: libre", round(paso["libre"], 2), "m")
    H = Suelo(X, Y, R, paso)
    with ProcessPoolExecutor(int(os.environ.get("BA11_PROCESOS", 5)), initializer=preparar, initargs=(dict(red=(X, Y, R, H, paso)), dict(RIO=RIO))) as h_: T_ = list(h_.map(un_tramo, range(len(X))))
    anchas = [a for a in json.load(open("salida/scs.json")) if a["tipo"] == "Road" and a["ancho"] and max(a["ancho"]) > 100 and a["nodos"]]; pt = lambda a: np.linspace(a["nodos"][0], a["nodos"][-1], 12)[:, [0, 2]]
    COSIDAS = ("35358868340f0001", "353583508c0f0001"); scs = cKDTree(np.vstack([pt(a) for a in anchas if a["uid"] not in COSIDAS])); corte = cKDTree(np.vstack([pt(a) for a in anchas if a["uid"] in COSIDAS]))      # ...menos donde acaba la autovia cortada: alli se cose a ras
    xe = P0+DIR0*np.arange(0, AUTOVIA+.1, 2.)[:, None]; EMP = trocear([xe], [np.full(len(xe), Y0)], dict(enlaces=[dict(de="", a="")]), H, dict(variante=-1), MEDIA6, [])[0]
    from solapes import puntos_scs; from matorral import empalme
    VIAS = cKDTree(np.vstack([np.vstack([puntos_scs()[0], empalme()])[:, [0, 2]], *X, CM.EJES]))              # todas las calzadas, puentes incluidos: debajo no crece nada
    oc = np.vstack([puntos_scs()[0][::3], *[np.array(a["nodos"], float) for a in json.load(open("salida/scs.json")) if a["tipo"] in ("Buildings", "Curve", "Company", "Service") and a["nodos"]]]); OCUPA, OCUPA_Y = cKDTree(oc[:, [0, 2]]), oc[:, 1]
    paisaje(H, X, R)
    print(sum(len(t["trozos"]) for t in T_), "carreteras"); A = np.vstack(X); losetas(H, scs, corte, round(min(A[:, 0].min(), CM.EJES[:, 0].min()))-467, A[:, 0].max()+470, min(A[:, 1].min()-200, P0[1]-330), round(A[:, 1].max())+450)
    from solapes import leer; M = list(leer()); coser(T_, M); coser([EMP], M)
    json.dump(dict(clases=US.CLASES, empalme=EMP, alturas_edificios=R['alt_ed'], piezas=[dict(p, y=h[p["nombre"]]) for p in R["piezas"]], enlaces=[dict(via=e["via"], de=e["de"], a=e["a"], nodo_de=e["nodo_de"], nodo_a=e["nodo_a"], **t) for e, t in zip(R["enlaces"], T_)]), open("salida/relieve.json", "w", encoding="utf-8"), ensure_ascii=False)
