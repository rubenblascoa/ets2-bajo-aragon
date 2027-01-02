"""MotorLand Aragón a tamaño real: sitio, alturas y capas del suelo. Todo en los metros de la ciudad (este, norte, alto), asi vale el mismo generador.
El circuito tiene el giro de la ciudad: llevarlo a su hueco es sumar T. Datos: OpenStreetMap (ODbL), MDT05 del IGN y ortofoto PNOA (CC BY 4.0 scne.es)."""
import json, os, sys, types
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
sys.path[:0] = ["scripts/datos", "scripts/replica"]
from geo import utm
SAL = "salida/circuito"; os.makedirs(SAL, exist_ok=True)
J = json.load(open("data/circuito.json", encoding="utf-8")); CIU = json.load(open("data/ciudad_1a1.json", encoding="utf-8")); LAT, LON, KN, KE = 41.0503, -.1326, 111200., 83930.
_g = np.radians(CIU["giro"]); CO, SE = np.cos(_g), np.sin(_g); _d = J["x"]-CIU["x"], J["z"]-CIU["z"]
T = np.array([CO*_d[0]+SE*_d[1], SE*_d[0]-CO*_d[1]]); SUBE = float(J.get("sube", 0.))        # desplazamiento, y metros que se suman a la altitud real para empalmar con las afueras
juego = lambda p: np.stack([CO*p[..., 0]+SE*p[..., 1]+CIU["x"], SE*p[..., 0]-CO*p[..., 1]+CIU["z"]], -1)
def de_juego(q): X, Z = q[..., 0]-CIU["x"], q[..., 1]-CIU["z"]; return np.stack([CO*X+SE*Z, SE*X-CO*Z], -1)
ll = lambda q: np.array([(q["lon"]-LON)*KE, (q["lat"]-LAT)*KN])+T
_p = np.array([(a, b) for a in np.linspace(-7100, -3800, 7) for b in np.linspace(400, 4100, 8)]); _u = np.array([utm(LAT+n/KN, LON+e/KE) for e, n in _p])
_A = np.linalg.lstsq(np.c_[_p, np.ones(len(_p))], _u, rcond=None)[0]; assert np.abs(np.c_[_p, np.ones(len(_p))]@_A-_u).max() < 1.
a_utm = lambda p: (np.asarray(p, float)-T)@_A[:2]+_A[2]
X0 = np.array([-7060., 410.])+T; NX, NY = 25*128, 28*128              # recuadro: la malla va en losetas de 128 m y el terreno en cuadros de 4
suave = lambda t: (lambda c: c*c*(3-2*c))(np.clip(t, 0, 1))
# La Estanca, al sur y pegada, como en la realidad
LAGO, ROT_SUR, ACCESO = 18080567, 55801983, 1
TIERRA = {386347300, 386349404, 386347090, 449457190, 449457191, 386347089, ACCESO}      # caminos sin asfaltar que rodean el embalse
LAGO_VIAS = TIERRA | {55801987, ROT_SUR, 232367069, 232367075, 386349403, 232367064, 232367065, 232367066, 232367067, 232367068, 1060445417, 1069383810, 1329438738}
RECORTA = {232367069: lambda q: q[..., 1]-T[1] > 985, 386349404: lambda q: ~((q[..., 0]-T[0] < -5745) & (q[..., 1]-T[1] < 1275))}      # los dos cabos que salian a la N-232 real, que aqui no pasa
E = json.load(open("data/osm/circuito.json", encoding="utf-8"))["elements"]
W = [(x["id"], x["tags"], np.array([ll(q) for q in x["geometry"]])) for x in E if x.get("geometry") and len(x["geometry"]) > 1]
NODOS = [(x["tags"], ll(x)) for x in E if x["type"] == "node"]
def dentro(p, m=0.):
    """En el recuadro del circuito (al este y al norte estan el karting y nuestras carreteras) o, mas abajo, en el de La Estanca."""
    x, y = np.asarray(p)-T; return bool(-7060+m < x < -4628-m and 2330+m < y < 3994-m or -7060+m < x < -3900-m and 410+m < y <= 2330+m)
def remuestra(P, paso, cerrado=False):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, round(d[-1]/paso)); s = np.linspace(0, d[-1], n+1); s = s[:-1] if cerrado else s; return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]
def alisa(q, k, cerrado):
    r = nd.gaussian_filter1d(q, k, 0, mode="wrap" if cerrado else "nearest")
    if not cerrado: r[0], r[-1] = q[0], q[-1]
    return r
def normal(q, cerrado):
    t = np.roll(q, -1, 0)-np.roll(q, 1, 0) if cerrado else np.gradient(q, axis=0); t = t/(np.hypot(*t.T)[:, None]+1e-9); return np.c_[t[:, 1], -t[:, 0]]      # a la derecha de la marcha
PASO = 2.5
PISTA = alisa(remuestra(np.array(J["trazado"])+T, PASO, True), 3.2, True)      # la larga, en el sentido de la marcha (contrario al reloj)
OTRAS = []                                                            # las demas pistas del recinto: variante de motos, trazado oeste, calle de boxes
_t = cKDTree(PISTA)
for i, t, P in W:
    if t.get("highway") == "raceway" and t.get("sport") != "karting" and dentro(P.mean(0)) and P[:, 0].max() < -5000+T[0]:
        q = remuestra(P, PASO)
        if np.percentile(_t.query(q)[0], 90) > 3: OTRAS.append((t.get("name") or str(i), alisa(q, 2., False), 5. if "Pit" in t.get("name", "") else 7.5 if i == 871207238 else 6.))
AREA = (PISTA[:, 0]@np.roll(PISTA[:, 1], -1)-PISTA[:, 1]@np.roll(PISTA[:, 0], -1))/2
if AREA < 0: PISTA = PISTA[::-1].copy()                               # area positiva = contrario al reloj: 10 curvas a izquierdas y 7 a derechas
VIALES = [(i, alisa(remuestra(P, PASO), 1.5, False), 4. if t["highway"] in ("tertiary",) else 3.2, t) for i, t, P in W if t.get("highway") in ("service", "tertiary", "unclassified") and t.get("service") != "parking_aisle" and len(P) > 1 and np.hypot(*np.diff(P, axis=0).T).sum() > 6]
CORTE = -5800.+T[0]                                                   # al este de aqui, en la rotonda norte, sigue nuestra TE-V-1336: la carretera real se corta y se empalma (scripts/red/red.py)
ESTE = lambda q: (q[..., 0] > CORTE) & (q[..., 1]-T[1] > 3400)         # parque tecnologico y segunda rotonda: su sitio lo ocupa la TE-V-1336 a la escala del juego
VIALES = [(i, q[~ESTE(q) & (RECORTA[i](q) if i in RECORTA else True)], w, t) for i, q, w, t in VIALES if i in LAGO_VIAS or all(dentro(x, 30) and x[1]-T[1] > 2360 for x in (q[0], q[-1])) and (~ESTE(q)).sum() > 3]
ORILLA = next((P for i, _, P in W if i == LAGO), None); AGUA = float(J["agua"])+SUBE; PRESA = next((P for _, t, P in W if t.get("waterway") == "dam"), None)
POL = lambda f: [P for _, t, P in W if f(t) and np.allclose(P[0], P[-1]) and len(P) > 3 and dentro(P.mean(0), 10)]
GRAVA = POL(lambda t: t.get("natural") == "sand"); CESPED = POL(lambda t: t.get("landuse") == "grass"); APARCA = POL(lambda t: t.get("amenity") == "parking" or t.get("area:highway")); PLAZAS = POL(lambda t: t.get("amenity") == "parking_space")
GRADAS = [P for P in POL(lambda t: t.get("leisure") == "bleachers") if P[:, 0].max() < -5250+T[0]]
EDIF = [(i, t, P[:-1]) for i, t, P in W if t.get("building") and dentro(P.mean(0), 10)]
VALLAS = [P for _, t, P in W if t.get("barrier") == "fence" and all(dentro(q, 10) for q in P)]; MUROS = [P for _, t, P in W if t.get("barrier") == "wall" and all(dentro(q, 10) for q in P)]
# --- alturas: modelo del terreno de 5 m, con cada pista y cada vial a su cota alisada
def _mdt():
    import tifffile; Z = nd.gaussian_filter(tifffile.imread("data/grande/ign/mdt05_oeste.tif").astype(np.float32), 1.1); return Z
def crudo(p, _m=[]):
    if not _m: _m.append(_mdt())
    p = np.asarray(p, float); u = a_utm(p.reshape(-1, 2)); return (nd.map_coordinates(_m[0], [(4552500-u[:, 1])/5-.5, (u[:, 0]-733700)/5-.5], order=1, mode="nearest")+SUBE).reshape(p.shape[:-1])
def sin_cuesta(p, h, m=.075):
    """Rellena las trincheras de los viales (la del tunel bajo la pista): ninguna cuesta pasa de m. p: puntos seguidos cada 2,5 m."""
    ij = cKDTree(p).query_pairs(4., output_type="ndarray"); ij = np.vstack([ij, ij[:, ::-1]]); d = np.hypot(*(p[ij[:, 0]]-p[ij[:, 1]]).T); h = h.copy()
    for _ in range(400):
        g = h.copy(); np.maximum.at(g, ij[:, 0], h[ij[:, 1]]-m*d)
        if np.abs(g-h).max() < .005: break
        h = g
    return h
def alturas():
    """Rejilla de 4 m. Manda la pista larga; luego las otras pistas; luego los viales."""
    G = np.dstack(np.meshgrid(np.arange(NX//4+1)*4.+X0[0], np.arange(NY//4+1)*4.+X0[1])); f = G.reshape(-1, 2); Z = crudo(f); libre = np.ones(len(f)); en = lambda q: nd.map_coordinates(Z.reshape(G.shape[:2]), ((q-X0)/4).T[::-1], order=1, mode="nearest")
    for grupo, plano, cae in (([(PISTA, True)], 11., 22.), ([(q, False) for _, q, _ in OTRAS], 9., 14.), ([(q, False) for _, q, _, _ in VIALES], 5.5, 8.)):
        H = [nd.gaussian_filter1d(en(q) if grupo[0][1] is False else crudo(q), 12 if c or plano > 6 else 6, mode="wrap" if c else "nearest") for q, c in grupo]; pts = np.vstack([q for q, _ in grupo]); t = cKDTree(pts); h = np.concatenate(H)
        if plano < 6: h = sin_cuesta(np.vstack([pts, PISTA]), np.r_[h, en(PISTA)])[:len(pts)]
        d, k = t.query(f, k=4); w = 1/np.maximum(d, .5)**3; y = (w*h[k]).sum(1)/w.sum(1); a = (1-suave((d[:, 0]-plano)/cae))*libre; Z = Z*(1-a)+y*a; libre = np.minimum(libre, suave((d[:, 0]-plano)/cae))
    Z = Z.reshape(G.shape[:2]); L = lago(f).reshape(Z.shape); via = np.array(cKDTree(np.vstack([q for _, q, _, _ in VIALES])).query(f)[0]).reshape(Z.shape)
    Z = np.where(L < 0, np.minimum(Z, AGUA-.15-2.6*suave(-L/22)), np.where(L < 12, np.maximum(Z, AGUA+.35*suave(L/5)+.05), Z)); Z = np.where((via < 6) & (L > -6), np.maximum(Z, AGUA+.5), Z)      # vaso del embalse: orilla suave, y ningun camino bajo el agua
    a, c = PRESA[0], PRESA[-1]; t = np.clip(((f-a)@(c-a))/((c-a)@(c-a)), 0, 1)[:, None]; dp = np.hypot(*(f-a-t*(c-a)).T).reshape(Z.shape); Z = np.where(dp < 9, np.minimum(Z, AGUA+.7), Z); Z = np.where((L > 3) & (L < 60), np.maximum(Z, AGUA+.15), Z)      # la tierra no asoma por encima de la presa
    return Z.astype(np.float32)
def amplio():
    """Altura real cada 10 m bastante mas alla del recuadro: la usan las afueras para que alrededor no haya montes inventados."""
    x, y = np.arange(-7180., -3290, 10), np.arange(70., 4490, 10); g = np.dstack(np.meshgrid(x, y))+T; np.save(f"{SAL}/amplio.npy", nd.gaussian_filter(crudo(g.reshape(-1, 2)).reshape(g.shape[:2]), 1.).astype(np.float32)); return float(x[0]+T[0]), float(y[0]+T[1])
def lago(p, _m=[]):
    """Metros hasta la orilla, negativos dentro del agua."""
    from PIL import Image, ImageDraw
    if not _m: im = Image.new("1", (NX//2+1, NY//2+1)); ImageDraw.Draw(im).polygon([tuple((q-X0)/2) for q in ORILLA], fill=1); m = np.array(im); _m.append((nd.distance_transform_edt(~m)-nd.distance_transform_edt(m))*2)
    q = (np.asarray(p, float)-X0)/2; return nd.map_coordinates(_m[0], q.T[::-1], order=1, mode="nearest")
# --- recinto: lo que lleva terreno propio. Distancia a pistas, viales, aparcamientos y edificios
def huella():
    from PIL import Image, ImageDraw
    im = Image.new("1", (NX//4+1, NY//4+1)); D = ImageDraw.Draw(im); pt = lambda P: [tuple((q-X0)/4) for q in P]
    for P in [PISTA]: D.line(pt(np.vstack([P, P[:1]])), fill=1, width=12); D.polygon(pt(P), fill=1)
    for _, q, _ in OTRAS: D.line(pt(q), fill=1, width=8)
    D.polygon(pt(ORILLA), fill=1); D.line(pt(np.vstack([ORILLA, ORILLA[:1]])), fill=1, width=7)
    for _, q, w, _ in VIALES:
        if len(q) > 1: D.line(pt(q), fill=1, width=7)
    for P in GRADAS+APARCA+[P for *_, P in EDIF]+GRAVA:
        if len(P) > 2: D.polygon(pt(P), fill=1)
    M = nd.binary_closing(np.pad(np.array(im), 30), iterations=12)[30:-30, 30:-30]; M = nd.binary_fill_holes(M); l, n = nd.label(M); M = l == l[tuple(((PISTA[0]-X0)/4).astype(int)[::-1])]
    return M
def distancia():
    """Metros hasta la huella del circuito; lo que esta pegado a nuestras carreteras de fuera es de ellas."""
    M = huella(); G = np.dstack(np.meshgrid(np.arange(M.shape[1])*4.+X0[0], np.arange(M.shape[0])*4.+X0[1])); f = np.vstack([de_juego(np.array(e["eje"])) for e in json.load(open("data/red.json", encoding="utf-8"))["enlaces"] if "s_motorland" not in (e["de"], e["a"])]); d = cKDTree(f).query(G.reshape(-1, 2))[0].reshape(M.shape)
    return (nd.distance_transform_edt(~(M & (d > 50)))*4).astype(np.float32)
RECINTO = 24.                                                         # metros alrededor de la huella que aun son del circuito
