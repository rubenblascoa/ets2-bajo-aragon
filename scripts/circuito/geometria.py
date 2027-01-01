"""MotorLand Aragón a tamaño real: pista, pianos, escapatorias, boxes y gradas, en metros reales desde la Plaza de España (este, norte, altitud).
Trazado y edificios: OpenStreetMap (ODbL). Alturas: MDT05 del IGN. Gradas, puente y colores: medidos en la ortofoto PNOA (CC BY 4.0 scne.es). Altos de gradas y edificios: estimados.
Uso: python scripts/circuito/geometria.py   -> comprueba longitudes y pendientes y pinta salida/circuito_planta.jpg y salida/circuito_3d.jpg"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates
sys.path[:0] = ["scripts/datos"]
from geo import utm
J = json.load(open("data/circuito.json", encoding="utf-8")); MEDIA = J["ancho"]/2; PASO = 5.
LAT, LON, KN, KE = 41.0503, -.1326, 111200., 83930.
# --- real <-> UTM 30: afin, suficiente en 3 km (se comprueba)
_p = np.array([(e, n) for e in np.linspace(-7000, -4200, 6) for n in np.linspace(2200, 4100, 5)]); _u = np.array([utm(LAT+n/KN, LON+e/KE) for e, n in _p])
_A = np.linalg.lstsq(np.c_[_p, np.ones(len(_p))], _u, rcond=None)[0]; assert np.abs(np.c_[_p, np.ones(len(_p))]@_A-_u).max() < 1.5
a_utm = lambda p: np.asarray(p, float)@_A[:2]+_A[2]
de_utm = lambda u: (np.asarray(u, float)-_A[2])@np.linalg.inv(_A[:2])
_T = None
def alt(p):
    global _T
    if _T is None: import tifffile; _T = tifffile.imread("data/grande/ign/mdt05_circuito.tif").astype(np.float32)
    p = np.asarray(p, float)
    if p.ndim == 1: return float(alt(p[None])[0])
    u = a_utm(p); return map_coordinates(_T, [(4552500-u[..., 1])/5-.5, (u[..., 0]-733700)/5-.5], order=1, mode="nearest")
foto = lambda x, y: de_utm((733900+(x+FX)/2, 4550300+(4000-(y+FY))/2))                      # pixel del recorte de boxes -> metros reales
_c = a_utm((-5560., 3040.)); FX, FY = int((_c[0]-733900)*2-800), int(4000-(_c[1]-4550300)*2-600)
def eje(P, cerrado):
    """Eje a paso fijo, sin los picos de OpenStreetMap, con altura alisada (la pista no copia los baches del modelo del terreno)."""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(4, round(d[-1]/PASO)); s = np.linspace(0, d[-1], n+1)[:-1 if cerrado else None]
    q = np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]; m = "wrap" if cerrado else "nearest"; r = gaussian_filter1d(q, 1.6, 0, mode=m)
    if not cerrado: r[0], r[-1] = q[0], q[-1]
    return r, gaussian_filter1d(alt(r), 6, mode=m)
def normal(q, cerrado):
    t = np.roll(q, -1, 0)-np.roll(q, 1, 0) if cerrado else np.gradient(q, axis=0); t = t/np.hypot(*t.T)[:, None]; return np.c_[t[:, 1], -t[:, 0]]       # hacia la derecha
def curvatura(q, cerrado):
    a, b, c = (np.roll(q, 2, 0), q, np.roll(q, -2, 0)) if cerrado else (q[np.maximum(np.arange(len(q))-2, 0)], q, q[np.minimum(np.arange(len(q))+2, len(q)-1)])
    x = (b[:, 0]-a[:, 0])*(c[:, 1]-b[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-b[:, 0]); l = np.hypot(*(b-a).T)*np.hypot(*(c-b).T)*np.hypot(*(c-a).T); return 2*x/np.maximum(l, 1e-6)          # + a la izquierda
GRIS, NARANJA, BLANCO, VERDE, GRAVA = (.16, .17, .20), (.85, .36, .18), (.93, .92, .90), (.16, .55, .36), (.70, .63, .54)
def pista():
    """Franjas a lo largo del eje: (nombre, desde, hasta, color o pareja de colores). Los pianos solo van en las curvas, como en la foto."""
    Q, Z = eje(J["trazado"][:-1]+J["trazado"][-1:], True); N = normal(Q, True); K = gaussian_filter1d(curvatura(Q, True), 2, mode="wrap"); o = []
    n = len(Q); p = lambda i, x, z=0.: np.array([*(Q[i % n]+N[i % n]*x), Z[i % n]+z])
    for i in range(n):
        j = i+1; f = lambda a, b, c, z=0.: o.append(([p(i, a, z), p(j, a, z), p(j, b, z), p(i, b, z)], c)); k = K[i]
        f(-MEDIA, MEDIA, GRIS)
        for s in (-1, 1): f(s*(MEDIA-.35), s*(MEDIA-.15), BLANCO, .01)                # linea blanca del borde
        if abs(k) > 1/400:
            for s in (-1, 1): f(s*MEDIA, s*(MEDIA+1.2), NARANJA if i % 2 else BLANCO, .03)
            fuera = 1 if k > 0 else -1; f(fuera*(MEDIA+1.2), fuera*(MEDIA+4), VERDE, .01); f(fuera*(MEDIA+4), fuera*(MEDIA+24), GRAVA, -.05)
    return o, Q, Z, K
def caja(o, a, b, ancho, z0, z1, col, techo=None):
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.hypot(*(b-a)); n = np.array([d[1], -d[0]])*ancho/2; P = [a-n, b-n, b+n, a+n]
    for i in range(4): A, B = P[i], P[(i+1) % 4]; o.append(([[*A, z0], [*B, z0], [*B, z1], [*A, z1]], tuple(np.array(col)*(.8+.2*(i % 2)))))
    o.append(([[*q, z1] for q in P], techo or col))
GRADAS = [((541, 28), (732, 168)), ((788, 218), (1158, 500))]; PUENTE = ((950, 384), (916, 436))      # pixeles de la ortofoto
def grada(o, a, b, Q, filas=14, fondo=11., alto=6.5):
    """Graderio escalonado que mira a la pista."""
    a, b = foto(*a), foto(*b); d = (b-a)/np.hypot(*(b-a)); n = np.array([d[1], -d[0]]); m = (a+b)/2; q = Q[np.hypot(*(Q-m).T).argmin()]; n = n if (q-m)@n > 0 else -n; z = float(np.median(alt(np.array([a, m, b]))))
    for k in range(filas):
        h = z+1.2+alto*k/filas; c = n*(fondo/2-(k+.5)*fondo/filas); caja(o, a+c, b+c, fondo/filas, z-1, h, (.55, .56, .55), (.62, .63, .62) if k % 2 else (.50, .52, .52))
    return float(np.hypot(*(b-a)))
def osm():
    d = json.load(open("data/osm/circuito.json", encoding="utf-8"))["elements"]; return {x["id"]: (x["tags"], np.array([((q["lon"]-LON)*KE, (q["lat"]-LAT)*KN) for q in x["geometry"]])) for x in d if x.get("tags", {}).get("building") and x.get("geometry")}
ALTO = {193752607: 11.5, 230261827: 7.5, 862816583: 4.}                # boxes, hospitalidad y centro medico: plantas de OpenStreetMap, metros por planta estimados
def edificios(o):
    for i, (t, P) in osm().items():
        c = P.mean(0)
        if not (-6900 < c[0] < -4250 and 2400 < c[1] < 4000): continue
        P = P[:-1] if np.allclose(P[0], P[-1]) else P; z = float(np.median(alt(P))); h = ALTO.get(i, 1+3.5*int(t.get("building:levels", 1)))
        for A, B in zip(P, np.roll(P, -1, 0)): v = (B-A)/max(np.hypot(*(B-A)), .01); o.append(([[*A, z-2], [*B, z-2], [*B, z+h], [*A, z+h]], tuple(np.array((.80, .79, .76))*(.78+.2*abs(v[0])))))
        o.append(([[*q, z+h] for q in P], (.86, .84, .78)))               # tejado entero; se parte en triangulos al hacer el modelo
def todo():
    o, Q, Z, K = pista(); g = [grada(o, a, b, Q) for a, b in GRADAS]; edificios(o)
    a, b = map(lambda p: foto(*p), PUENTE); z = float(alt((a+b)/2)); d = (b-a)/np.hypot(*(b-a)); caja(o, a-d*4, b+d*4, 3., z+6.5, z+8.3, (.25, .27, .30))
    for q in (a-d*4, b+d*4): caja(o, q-d*.6, q+d*.6, 2.4, z-1, z+6.5, (.5, .5, .5))
    return o, Q, Z, K, g
def planta(o, sal):
    """Nuestra geometria encima de la ortofoto: lo que no case, se ve."""
    from PIL import ImageDraw
    I = Image.open("data/grande/pnoa/circuito_50cm.jpg").convert("RGB"); A = I.copy(); D = ImageDraw.Draw(A)
    for p, c in o: u = a_utm(np.array(p)[:, :2]); D.polygon([(x, y) for x, y in np.c_[(u[:, 0]-733900)*2, 4000-(u[:, 1]-4550300)*2]], fill=tuple(int(255*v) for v in c))
    r = (FX-100, FY-60, FX+1700, FY+1290); B = Image.new("RGB", (3600, 1350)); B.paste(I.crop(r), (0, 0)); B.paste(A.crop(r), (1800, 0)); B.resize((1800, 675)).save(sal, quality=88); A.resize((1500, 1000)).save(sal.replace("planta", "entero"), quality=88)
def vista(o, ojo, mira, sal, W=1500, H=800, f=1100.):
    """Perspectiva sencilla de cerca a lejos, con el terreno real y los colores de la foto."""
    from PIL import ImageDraw
    F = np.asarray(Image.open("data/grande/pnoa/circuito_50cm.jpg").reduce(4)); ojo = np.array([*ojo[:2], float(alt(np.array(ojo[:2])))+ojo[2]]); m = np.array([*mira, float(alt(np.array(mira)))]); w = m-ojo; w /= np.linalg.norm(w); r = np.cross(w, (0, 0, 1)); r /= np.linalg.norm(r); up = np.cross(r, w)
    g = 12.; X, Y = np.meshgrid(np.arange(-6900, -4300, g), np.arange(2350, 4000, g)); S = np.stack([X, Y], -1); E = alt(S)-.6; u = a_utm(S+g/2); C = F[np.clip(((4000-(u[..., 1]-4550300)*2)/4).astype(int), 0, F.shape[0]-1), np.clip(((u[..., 0]-733900)/2).astype(int), 0, F.shape[1]-1)]
    S3 = np.dstack([S, E]); suelo = [([S3[i, j], S3[i, j+1], S3[i+1, j+1], S3[i+1, j]], tuple(C[i, j]/255)) for i in range(len(S)-1) for j in range(S.shape[1]-1) if np.hypot(*(S[i, j]-ojo[:2])) < 1500]
    I = Image.new("RGB", (W, H), (176, 200, 222)); D = ImageDraw.Draw(I)
    for capa in (suelo, o):
        L = []
        for p, c in capa:
            v = np.array(p)-ojo; z = v@w
            if z.min() > 2: L.append((z.mean(), np.c_[W/2+f*(v@r)/z, H/2-f*(v@up)/z], c))
        for z, q, c in sorted(L, key=lambda t: -t[0]): D.polygon([tuple(x) for x in q], fill=tuple(int(255*min(1, v)) for v in c))
    I.save(sal, quality=90)
if __name__ == "__main__":
    o, Q, Z, K, g = todo(); s = np.hypot(*(np.roll(Q, -1, 0)-Q).T); pen = (np.roll(Z, -1)-Z)/s
    print("pista", round(float(s.sum()), 1), "m; oficial", J["oficial"]["larga"], "| desnivel", round(float(np.ptp(Z)), 1), "m | pendiente", round(float(pen.min()*100), 1), "a", round(float(pen.max()*100), 1), "% | radio minimo", round(float(1/np.abs(K).max()), 1), "m | gradas", [round(x) for x in g], "m |", len(o), "caras")
    planta(o, "salida/circuito_planta.jpg"); a = foto(1500, 860); vista(o, (*a, 45.), foto(820, 330), "salida/circuito_3d.jpg")
