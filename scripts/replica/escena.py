"""Alcañiz a tamaño real en 3D, con datos reales: plantas y alturas (Catastro), tejados y arboles (color de la foto aerea PNOA),
relieve de 5 m (IGN) y calles, pasos, stops y rotondas (OpenStreetMap). Metros; origen en la Plaza de España."""
import json, os, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
sys.path[:0] = ["scripts/datos"]; from geo import utm
Image.MAX_IMAGE_PIXELS = None
O = np.array([741000., 4548300.]); X0, LX, LY = np.array([738592., 4546900.])-O, 4008, 3000      # el oeste, hasta pasar la segunda rotonda de la avenida Zaragoza
from tramos_geo import rad_l as rad
def ll(la, lo): return np.array(utm(la, lo))-O
J = lambda f: json.load(open(f, encoding="utf-8"))["elements"]
# --- suelo y foto -----------------------------------------------------------------------------------
_m = nd.gaussian_filter(np.array(Image.open("data/grande/ign/mdt05_alcaniz_w.tif")).astype(float), 1.4)      # el dato va en metros enteros
_niv = np.load("salida/replica/nivel.npy") if os.path.exists("salida/replica/nivel.npy") else None      # terreno allanado bajo las calles (nivelar.py)
def alt(p):
    p = np.asarray(p, float); c = (p[..., 0]+O[0]-738392)/5-.5; r = (4550100-p[..., 1]-O[1])/5-.5
    z = nd.map_coordinates(_m, [r.ravel(), c.ravel()], order=1, mode="nearest").reshape(c.shape)
    return z if _niv is None else z+nd.map_coordinates(_niv, [((p[..., 1]-X0[1])/4).ravel(), ((p[..., 0]-X0[0])/4).ravel()], order=1, mode="nearest").reshape(c.shape)
def foto(n):
    F = Image.new("RGB", (2*n, 2*n)); [F.paste(Image.open(f"data/grande/pnoa/{i}{j}.jpg").resize((n, n), Image.BOX), (i*n, (1-j)*n)) for i in (0, 1) for j in (0, 1)]
    W = round(n*1008/1500); G = Image.new("RGB", (W+2*n, 2*n)); G.paste(F, (W, 0)); [G.paste(Image.open(f"data/grande/pnoa/w{j}.jpg").resize((W, n), Image.BOX), (0, (1-j)*n)) for j in (0, 1)]
    return np.array(G)[::-1]                                       # fila 0 = sur
def guardado(n, hacer, *fuentes):
    """Mapa grande guardado en disco y compartido por todos los procesos: asi no hay una copia en la memoria de cada uno. Se rehace si cambia lo que lo produce."""
    import hashlib, glob
    k = hashlib.md5("".join(f"{f}{os.stat(f).st_size}{os.stat(f).st_mtime_ns}" for f in fuentes).encode()).hexdigest()[:10]; f = f"salida/replica/{n}_{k}.npy"
    if not os.path.exists(f):
        t = f"{f}.{os.getpid()}.npy"; np.save(t, hacer())
        try: os.replace(t, f)
        except PermissionError: os.remove(t)                         # otro proceso lo ha hecho a la vez
        for v in glob.glob(f"salida/replica/{n}_*.npy"):
            if os.path.abspath(v) != os.path.abspath(f) and v.count(".") == 1:
                try: os.remove(v)
                except PermissionError: pass
    return np.asarray(np.load(f, mmap_mode="r"))
F1 = guardado("foto1", lambda: foto(1500).astype(np.float32)/255, __file__, *[f"data/grande/pnoa/{n}.jpg" for n in ("00", "01", "10", "11", "w0", "w1")])                              # 1 m por pixel
def px(p, r=1.): return ((np.asarray(p)-X0)/r).astype(int)
# --- edificios --------------------------------------------------------------------------------------
E = json.load(open("salida/replica_edificios.json"))
E["44013A05406555"]["cuerpos"] = [c for c in E["44013A05406555"]["cuerpos"] if np.hypot(*(np.mean(c["p"][0], 0)-O-(524, 598))) > 15]      # sigue en el Catastro, pero OpenStreetMap pasa la calle nueva por encima: caseta del Camino de la Via (captura de Ruben, 2026-12-31)
def area(p): x, y = np.asarray(p).T; return .5*(np.dot(x, np.roll(y, -1))-np.dot(y, np.roll(x, -1)))
def limpia(p):
    p = np.asarray(p, float)-O; p = p[:-1] if np.allclose(p[0], p[-1]) else p
    p = p[np.hypot(*(p-np.roll(p, 1, 0)).T) > .05]; return p if len(p) < 3 or area(p) > 0 else p[::-1]
def orejas(p):
    """Triangula un poligono simple (sentido contrario al reloj)."""
    I, T, v = list(range(len(p))), [], 0
    while len(I) > 3 and v < 2*len(I):
        n = len(I); a, b, c = I[v % n-1], I[v % n], I[(v % n+1) % n]; A, B, C = p[a], p[b], p[c]
        k = (B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0])
        if k > 1e-9:
            q = p[[i for i in I if i not in (a, b, c)]]; s = lambda U, V: (V[0]-U[0])*(q[:, 1]-U[1])-(V[1]-U[1])*(q[:, 0]-U[0])
            if not np.any((s(A, B) >= -1e-9) & (s(B, C) >= -1e-9) & (s(C, A) >= -1e-9)): T.append((a, b, c)); I.remove(b); v = 0; continue
        elif abs(k) <= 1e-9: I.remove(b); v = 0; continue
        v += 1
    return T+([tuple(I)] if len(I) == 3 else [])
# Colores vistos en la foto oficial de cada fachada (solo mirados): pared, franjas, planta baja, estilo
h = lambda s: tuple((int(s[i:i+2], 16)/255)**1.15 for i in (0, 2, 4))
VISTO = {"1785001YL4418F": ("33456B", "D9D9D6", "D9D9D6", 4), "1586102YL4418F": ("E9E5DC", "B5623C", "CDD2D6", 1), "1586103YL4418F": ("DDBB6E", "C79A52", "CFA092", 1),
 "1586101YL4418F": ("CDB792", "D9BE7C", "E3DCCB", 1), "1586104YL4418F": ("D9B566", "C9A45A", "D8D2C0", 1), "1586105YL4418F": ("D9AE58", "7A4A34", "D8C080", 1),
 "1485409YL4418F": ("D9CDA6", "7E5140", "CBBF9C", 1), "1486006YL4418E": ("E09A40", "D28A34", "D9922F", 0), "1587601YL4418E": ("DAD8D2", "C8682F", "B9BABA", 1),
 "0686401YL4408N": ("CDBB85", "C3AE76", "7C6E58", 0), "0687220YL4408N": ("E8BC42", "8E3B2C", "E8BC42", 1), "0686402YL4408N": ("DAD3C6", "D2CABB", "C3A58A", 0),
 "0686905YL4408N": ("D6C6A6", "CDBB98", "8E8A80", 0), "0686906YL4408N": ("DCBE88", "DCBE88", "A9A295", 0), "0785113YL4408N": ("7E4F3F", "D8CFB8", "CFC9BC", 1),
 "0687219YL4408N": ("DDD8CC", "D2CCBF", "B7A88C", 0), "0686004YL4408N": ("CDBE9F", "DAD5C9", "D8BE84", 0), "1687801YL4418F": ("EFEDE8", "EFEDE8", "EFEDE8", 2),
 "1086604YL4418E": ("D9B685", "D9B685", "D9B685", 2), "1083205YL4418C": ("CDA97A", "CDA97A", "CDA97A", 2), "1085503YL4418E": ("CFAD7E", "CFAD7E", "CFAD7E", 2),
 "1379802YL4417G": ("BFB08E", "B3A483", "BFA468", 0), "1184201YL4418C": ("C9A677", "C9A677", "C9A677", 2)}
GAMA = [h(c) for c in "E3D3B0 D9BC82 E8E2D4 D6A866 CFB99A C98F6A DCCFB8 C7A878 E6D8BE B9714F".split()]      # gama vista en 30 fachadas; las demas, provisionales
GAMA_ALTA = [h(c) for c in "EDE6D6 E4D3AE B5835F EFEAE0 DDBE82 A8745A E8DCC4 C99A72 F0E8D8 D8C3A0".split()]      # bloques altos, mirando fotos libres de la avenida Aragon y Galan Bergua: crema, blanco y ladrillo
TOROS = "1687801YL4418F"
ALTO = {"1687801YL4418F": 6.5, "1086604YL4418E": 24.}               # el Catastro dice "1 planta": alto estimado a ojo por la foto
ALTO_EN = [((-3, 38), 15.7), ((0, 21), 14.), ((-16, -215), 13.4), ((10, -238), 19.5), ((2, -168), 18.5), ((-33, -227), 19.), ((-20, -179), 23.), ((-5, -189), 8.5), ((-5, -174), 10.5)]      # Lonja, Ayuntamiento y castillo, por cuerpos: a ojo por las fotos
def alto(r, n, c, est=0): return next((H for q, H in ALTO_EN if np.hypot(*(np.asarray(c)-q)) < 1.6), None) or ALTO.get(r, n*3.05+.65 if n > 1 else 3.6 if est != 3 else 6.)
ERRATAS = {"0589811YL4408N": 2}                                     # el Catastro dice 22 plantas en 36 m2 de 1940: errata, por comprobar
def nave(ed, n, p):
    """Se hace como nave: industria y campo, y los locales grandes de una o dos plantas (hipermercado, almacenes)."""
    x, y = p[:, 0], p[:, 1]; return ed["uso"][:3] in ("ind", "agr") and n < 3 or ed["uso"] in ("2_retail", "1_office") and n < 3 and abs(x@np.roll(y, -1)-y@np.roll(x, -1))/2 > 450
B, _d = [], None
def sobra(r, c):
    global _so
    if _so is None: import gasolineras; _so = gasolineras.sobra
    return _so(r, c)
_so = None
_im = Image.new("1", (2*LX, 2*LY)); _dr = ImageDraw.Draw(_im)
for r, e in E.items():
    for c in e["cuerpos"]:
        q = [limpia(p) for p in c["p"]]
        if len(q[0]) > 2 and sobra(r, q[0].mean(0)): continue
        if len(q[0]) < 3 or np.any(q[0] < X0+3) or np.any(q[0] > X0+(LX-3, LY-3)): continue
        B.append((r, e, ERRATAS.get(r, c["n"]), q))
        _dr.polygon([tuple(v) for v in (q[0]-X0)*2], fill=1)
        for a in q[1:]:
            if len(a) > 2: _dr.polygon([tuple(v) for v in (a-X0)*2], fill=0)
EDI = guardado("edi", lambda: np.array(_im), __file__, "salida/replica_edificios.json", "scripts/replica/gasolineras.py"); DE = guardado("de", lambda: (nd.distance_transform_edt(~EDI)/2).astype(np.float32), __file__, "salida/replica_edificios.json", "scripts/replica/gasolineras.py")          # medio metro por pixel; distancia al edificio mas cercano
def hay(p): i, j = px(p, .5); return EDI[min(max(j, 0), 2*LY-1), min(max(i, 0), 2*LX-1)]

class Malla:
    def __init__(s): s.t, s.n, s.u, s.k, s.c, s.c2, s.c3, s.d = ([] for _ in range(8))
    def tri(s, T, k, c, u=None, n=None, c2=None, c3=None, d=(0, 0, 0, 0)):
        T = np.asarray(T, float).reshape(-1, 3, 3)
        if n is None: n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n = np.repeat(n[:, None], 3, 1)
        m = len(T); f = lambda v: np.broadcast_to(np.asarray(v, float), (m, 3)).copy()
        s.t.append(T); s.n.append(np.broadcast_to(n, T.shape).copy()); s.u.append(np.zeros((m, 3, 2)) if u is None else np.asarray(u, float).reshape(m, 3, 2))
        s.k.append(np.full(m, k)); s.c.append(f(c)); s.c2.append(f(c if c2 is None else c2)); s.c3.append(f(c if c3 is None else c3)); s.d.append(np.broadcast_to(np.asarray(d, float), (m, 4)).copy())
    def caja(s, c, dx, dy, l, a, z0, z1, k, col, col2=None):
        """Caja: centro, direccion, largo, ancho y alturas."""
        d, e = np.array([dx, dy])*l/2, np.array([-dy, dx])*a/2; P = [c-d-e, c+d-e, c+d+e, c-d+e]
        for i in range(4): s.pared(P[i], P[(i+1) % 4], z0, z1, k, col, col2)
        q = [np.append(p, z1) for p in P]; s.tri([q[0], q[1], q[2], q[0], q[2], q[3]], 3, col)
    def pared(s, a, b, z0, z1, k, col, col2=None):
        l = np.hypot(*(b-a)); A, B_, C, D = [*a, z0], [*b, z0], [*b, z1], [*a, z1]; H = z1-z0
        s.tri([A, B_, C, A, C, D], k, col, [(0, 0), (l, 0), (l, H), (0, 0), (l, H), (0, H)], c2=col2)
    def junta(s): return [np.concatenate(v) for v in (s.t, s.n, s.u, s.k, s.c, s.c2, s.c3, s.d)]

def edificios(M, cerca=None):
    """Sin `cerca`: todos los edificios. Con `cerca`: solo los balcones con vuelo a menos de 170 m."""
    import monumentos
    for r, e, n, q in B:
        if r == TOROS or monumentos.es_torre(q[0].mean(0)) or cerca is not None and np.hypot(*(q[0]-cerca).T).min() > 170: continue
        p = q[0]; c = p.mean(0); s = (int(r[:7]) if r[:7].isdigit() else sum(map(ord, r))) % 997; z0 = float(np.median(alt(p))); v = VISTO.get(r)
        w1, w2, w3, est = (h(v[0]), h(v[1]), h(v[2]), v[3]) if v else (GAMA[s % 10], GAMA[(s*7) % 10], GAMA[(s*3) % 10], 3 if nave(e, n, q[0]) else int(s % 5 == 0 and n > 3))
        H = alto(r, n, c, est)
        i, j = px(p).T; k = Image.new("L", (int(np.ptp(i))+1, int(np.ptp(j))+1)); ImageDraw.Draw(k).polygon([(int(a), int(b)) for a, b in zip(i-i.min(), j-j.min())], fill=1, outline=1)
        t = F1[j.min():j.max()+1, i.min():i.max()+1][np.array(k) > 0]; t = np.median(t, 0) if len(t) else np.array((.6, .5, .4)); teja = t[0] > t[2]*1.12 and n < 7
        t = t*max(1., .42/max(.05, t.mean()))                           # si en la foto le daba la sombra, se aclara
        t = np.clip(t, .12, .85)**1.7*np.array((1.0, .93, .88)); T = orejas(p); z1 = z0+H
        # cubierta a dos aguas por el eje largo; el tejado plano se queda plano
        ang = np.radians(np.arange(0, 180, 5)); ej = np.stack([np.cos(ang), np.sin(ang)], 1); pr = (p-c)@ej.T; an = np.ptp(pr, 0); g = int(np.argmin(an)); D = ej[g]; mid = (pr[:, g].max()+pr[:, g].min())/2; W = an[g]
        pend = .32 if teja and W < 22 else .12 if teja else 0
        za = lambda x: z1+pend*(W/2-np.abs((x-c)@D-mid))
        A = np.array([[p[a] for a in t3] for t3 in T]).reshape(-1, 3, 2)
        if pend and len(A):                                         # parte los triangulos por la cumbrera
            R = []
            for t3 in A:
                l = (t3-c)@D-mid
                for sg in (1, -1):
                    o = []
                    for a in range(3):
                        b = (a+1) % 3
                        if l[a]*sg >= 0: o.append(t3[a])
                        if l[a]*l[b] < 0: o.append(t3[a]+(t3[b]-t3[a])*l[a]/(l[a]-l[b]))
                    R += [(o[0], o[a], o[a+1]) for a in range(1, len(o)-1)]
            A = np.array(R).reshape(-1, 3, 2)
        if len(A) and cerca is None:
            E_ = np.array([-D[1], D[0]]); M.tri(np.dstack([A, za(A)]), 2 if teja else 3, t, np.dstack([(A-c)@E_, (A-c)@D]))
        for a in q:
            N_ = len(a)
            for i0 in range(N_):
                P, Q = a[i0], a[(i0+1) % N_]; l = np.hypot(*(Q-P))
                if l < .1: continue
                d = (Q-P)/l; f = np.array([d[1], -d[0]]); libre = not hay((P+Q)/2+f*1.); ls, lq = (P-c)@D-mid, (Q-c)@D-mid
                if cerca is None: pts = [P]+([P+(Q-P)*ls/(ls-lq)] if pend and ls*lq < 0 else [])+[Q]
                for P1, Q1 in zip(pts, pts[1:]) if cerca is None else ():
                    u0, u1 = np.hypot(*(P1-P)), np.hypot(*(Q1-P)); zp, zq = float(za(P1)), float(za(Q1)); lo = z0-4
                    M.tri([[*P1, lo], [*Q1, lo], [*Q1, zq], [*P1, lo], [*Q1, zq], [*P1, zp]], 1 if libre else 3, w1 if libre else (.62, .52, .42),
                          [(u0, -4), (u1, -4), (u1, zq-z0), (u0, -4), (u1, zq-z0), (u0, zp-z0)], c2=w2, c3=w3, d=(l, n, s, est))
                if libre and cerca is not None and n > 2 and est < 2 and np.hypot(*(cerca-(P+Q)/2)) < 170:   # balcones con vuelo
                    k = max(1., round(l/3.1)); w = l/k
                    for b in range(int(k)):
                        x = np.sin(b*12.9898+5*78.233+s*37.719)*43758.5453
                        if x-np.floor(x) >= .45: continue
                        for t in range(n-1):
                            m, z = P+d*(b+.5)*w+f*.45, z0+3.7+t*3.05; M.caja(m, *d, min(2.2, w-.3), .9, z-.12, z, 3, np.array(w1)*.8)
                            an2 = min(2.2, w-.3)/2; e1, e2 = m-d*an2+f*.42, m+d*an2+f*.42; M.pared(e1, e2, z, z+1, 5, (.16, .17, .18), w1); M.pared(e1-f*.85, e1, z, z+1, 5, (.16, .17, .18), w1); M.pared(e2, e2-f*.85, z, z+1, 5, (.16, .17, .18), w1)

# --- arboles: manchas verdes oscuras de la foto, fuera de los edificios ------------------------------
def arboles():
    r, g, b = np.moveaxis(F1, 2, 0); lum = F1.mean(2); v = (g > r*1.03) & (g > b*1.05) & (lum < .42) & (DE[::2, ::2] > .8)
    v = nd.binary_opening(v, iterations=1); d = nd.gaussian_filter(nd.distance_transform_edt(v), 1.); p = (d == nd.maximum_filter(d, 5)) & (d > .9)
    j, i = np.nonzero(p); return np.stack([i+.5, j+.5], 1)+X0, np.clip(d[j, i]*1.5, 1.5, 4.8), F1[j, i]
_g = (1+5**.5)/2; _V = np.array([(-1, _g, 0), (1, _g, 0), (-1, -_g, 0), (1, -_g, 0), (0, -1, _g), (0, 1, _g), (0, -1, -_g), (0, 1, -_g), (_g, 0, -1), (_g, 0, 1), (-_g, 0, -1), (-_g, 0, 1)], float); _V /= np.linalg.norm(_V[0])
_T = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
def esfera(n):
    t = _V[_T]
    for _ in range(n):
        a, b, c = t[:, 0], t[:, 1], t[:, 2]; ab, bc, ca = a+b, b+c, c+a; t = np.concatenate([np.stack(k, 1) for k in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))]); t /= np.linalg.norm(t, axis=2, keepdims=True)
    return t
def bosque(M, P, R, C, cerca=None):
    dc = np.hypot(*(P-cerca).T) if cerca is not None else np.full(len(P), 1e9); z = alt(P)
    for m, n in ((dc < 150, 3), ((dc >= 150) & (dc < 600), 1), (dc >= 600, 0)):
        if not m.any(): continue
        e = esfera(n); w = 1+.16*np.sin(e[..., :1]*7+e[..., 1:2]*5)*np.cos(e[..., 2:]*6)+(.09*np.sin(e[..., :1]*19)*np.sin(e[..., 1:2]*17+1)*np.sin(e[..., 2:]*18) if n > 2 else 0) if n else 1.; e2 = e*w
        c = np.stack([P[m, 0], P[m, 1], z[m]+R[m]*1.55], 1); t = c[:, None, None]+e2[None]*(R[m, None, None, None]*np.array((1, 1, 1.05))); k = len(e)
        col = np.clip(C[m]*np.array((.95, 1.12, .75)), .06, .4)
        M.tri(t.reshape(-1, 3, 3), 4, np.repeat(col, k, 0), n=np.broadcast_to(e[None], t.shape).reshape(-1, 3, 3))
    for p, r in zip(P[dc < 220], R[dc < 220]): M.caja(p, 1, 0, .28, .28, alt(p)-.3, alt(p)+r*1.1, 3, (.33, .25, .18))
def mata(M, p, r, H): e = esfera(2); M.tri(np.array([*p, alt(p)])+e*np.array((r, r, H)), 4, (.12, .2, .08), n=e)
def cipres(M, p, H=9., r=1.):
    e = esfera(2); M.tri(np.array([*p, alt(p)+H/2])+e*np.array((r, r, H/2)), 4, (.10, .16, .08), n=e)

# --- calles -----------------------------------------------------------------------------------------
ANCHA = 1.3                                                         # Rubén pidio calles mas anchas que las reales (decision 029); se ensancha solo donde cabe
ANCHO = dict(trunk=7.4, trunk_link=5, secondary=7, secondary_link=5, tertiary=6.6, tertiary_link=5, unclassified=5.6, residential=5.4, living_street=4.6, service=3.8, pedestrian=0, track=3)
VIAS = []
for e in J("data/osm/alcaniz_vias.json"):
    t = e["tags"]; hw = t.get("highway")
    if "geometry" not in e or hw not in ANCHO or t.get("tunnel"): continue
    p = np.array([ll(g["lat"], g["lon"]) for g in e["geometry"]]); un = t.get("oneway") == "yes" or t.get("junction") == "roundabout"; ca = int(float((t.get("lanes") or "0").split(";")[0]))
    w = 6. if "Andrade" in t.get("name", "") and not un else ca*3.5+.6 if ca else ANCHO[hw]*(.62 if un and hw != "service" else 1)
    if t.get("junction") == "roundabout": w = max(w, 7.) if ca != 1 else 5.5
    VIAS.append(dict(id=e["id"], p=p, w=w, un=un, hw=hw, n=t.get("name", ""), rot=t.get("junction") == "roundabout", ref=t.get("ref", ""), ca=ca))
def tira(p, paso=2.):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; k = max(2, int(s[-1]/paso)+1); q = np.linspace(0, s[-1], k); return np.stack([np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], 1), q
for v in VIAS:
    q, s = tira(v["p"]); g = np.gradient(q, axis=0); g /= np.hypot(*g.T)[:, None]+1e-9; i, j = np.clip(px(q, .5), 0, (2*LX-1, 2*LY-1)).T
    libre = nd.minimum_filter1d(DE[j, i], 5); v.update(q=q, s=s, g=g, nn=np.stack([-g[:, 1], g[:, 0]], 1), m=nd.gaussian_filter1d(np.clip(np.maximum(np.minimum(v["w"]/2, libre-.9), np.minimum(v["w"]/2*(1 if v["rot"] or v["hw"] == "track" else ANCHA), libre-1.5)), 1.2 if v["w"] else 0, 9), 2) if len(q) > 3 else np.full(len(q), v["w"]/2))
ANCHOS = {v["id"]: 2*float(np.percentile(v["m"], 30)) for v in VIAS if v["w"]}      # ancho que queda de verdad en cada calle
NOD = [(ll(e["lat"], e["lon"]), e["tags"]) for e in J("data/osm/inv_nodos.json") if e["tags"].get("highway") in ("crossing", "stop", "give_way")]
PAL = np.array([(0, 0, 0), (.225, .228, .235), (.60, .55, .49), (.42, .41, .39), (.90, .90, .87), (.27, .37, .15), (.13, .26, .25), (.62, .50, .36), (.56, .34, .27), (.70, .56, .38), (.80, .80, .82), (.80, .66, .20)])
# 1 asfalto 2 acera 3 bordillo 4 pintura 5 hierba 6 agua 7 tierra 8 pista 9 albero 10 mediana clara 11 amarillo
AGUA = [np.array([ll(g["lat"], g["lon"]) for g in e["geometry"]]) for e in (lambda d: d.get("elements", d) if isinstance(d, dict) else d)(json.load(open("data/grande/osm/inv_lineas.json", encoding="utf-8"))) if e.get("tags", {}).get("natural") == "water" and "geometry" in e]
_g2 = lambda d: d.get("elements", d) if isinstance(d, dict) else d
PISTAS = [(np.array([ll(g["lat"], g["lon"]) for g in z["geometry"]]), z["tags"]) for z in _g2(json.load(open("data/grande/osm/inv_zonas.json", encoding="utf-8"))) if z.get("tags", {}).get("leisure") in ("pitch", "swimming_pool") and len(z.get("geometry") or []) > 3]
_urb = guardado("urb", lambda: nd.gaussian_filter((nd.distance_transform_edt(DE < 22)/2 > 13).astype(np.float32), 2), __file__, "salida/replica_edificios.json", "scripts/replica/gasolineras.py")       # manzanas y sus huecos, sin salir al campo
def suelo(c, r, res):
    """Plano de materiales de un cuadrado de lado 2r a `res` metros por pixel."""
    n = int(2*r/res); o = np.asarray(c, float)-r; im = Image.new("L", (n, n)); D = ImageDraw.Draw(im); P = lambda p: [tuple(v) for v in ((np.asarray(p)-o)/res)]
    y, x = np.mgrid[0:n, 0:n]; i, j = [np.clip(((k+.5)*res+o[a]-X0[a]), 0, (LX, LY)[a]-1).astype(int) for a, k in ((0, x), (1, y))]
    verde = nd.gaussian_filter((F1[..., 1] > F1[..., 0]*1.02) & (F1.mean(2) < .55), 1.6, output=np.float32)
    f = lambda A, k: nd.zoom(A, 1) if k is None else nd.map_coordinates(A, [((np.arange(n)+.5)*res+o[1]-X0[1])[:, None].repeat(n, 1)/k-.5, ((np.arange(n)+.5)*res+o[0]-X0[0])[None].repeat(n, 0)/k-.5], order=1, mode="nearest", output=np.float32)
    base = np.where(f(verde, 1.) > .5, 5, np.where(f(_urb, .5) > .5, 2, 0)).astype(np.uint8); im = Image.fromarray(base); D = ImageDraw.Draw(im)
    for a in AGUA:
        if np.all(a.max(0) > o) and np.all(a.min(0) < o+2*r) and len(a) > 2: D.polygon(P(a), fill=6)
    for a, t in PISTAS:                                              # pistas y piscinas; el color, el de la foto
        if not (np.all(a.max(0) > o-20) and np.all(a.min(0) < o+2*r+20)) or np.any(rad(a) > 1300) or t.get("sport") == "bullfighting": continue
        if t["leisure"] == "swimming_pool": D.polygon(P(a), fill=6); continue
        I_ = px(a); m = F1[I_[:, 1].min():I_[:, 1].max()+1, I_[:, 0].min():I_[:, 0].max()+1].mean((0, 1)); ver = m[1] > m[0]; q = P(np.r_[a, a[:2]])
        if ver and abs(area(a)) > 3000: D.line(q, fill=8, width=int(16/res), joint="curve")          # la pista de atletismo rodea al campo
        D.polygon(P(a), fill=5 if ver else 8); D.line(q, fill=4, width=max(1, int(.12/res)))
    V = [v for v in VIAS if np.all(v["q"].max(0) > o-20) and np.all(v["q"].min(0) < o+2*r+20)]
    for ex, mat in ((2.2, 2), (.25, 3), (0, 1)):
        for v in V:
            if v["hw"] == "pedestrian": 
                if mat == 2: D.line(P(v["q"]), fill=2, width=max(1, int(5/res)))
                continue
            if v["hw"] == "track" and mat != 1: continue
            if ex == 2.2 and v["hw"] in ("service",): continue
            w = v["m"]+ex; f = 7 if v["hw"] == "track" else mat
            if v["rot"] or len(v["q"]) < 3: pass
            D.polygon(P(np.r_[v["q"]+v["nn"]*w[:, None], (v["q"]-v["nn"]*w[:, None])[::-1]]), fill=f)
            for e in (0, -1): c0 = (v["q"][e]-o)/res; w0 = w[e]/res; D.ellipse([*(c0-w0), *(c0+w0)], fill=f)
    # rotondas: OSM da el eje del anillo; dentro, bordillo e isla
    cen = []
    for a in anillos():
        ce, ra = a
        if not np.all(np.abs(ce-c) < r+20): continue
        tipo = next((t for q, t in CENTROS if np.hypot(*(q-ce)) < 12), None)          # lo que hay dentro, visto en la foto aerea
        for k, m in dict(fuente=((6.9, 3), (6.7, 8), (5.6, 10), (5.3, 6)), ladrillo=((6., 3), (5.8, 8), (2.4, 2)))[tipo] if tipo else ((ra-3.9, 4), (ra-4., 3), (ra-4.2, 8), (ra-5., 5)):
            if k > .4: D.ellipse([*((ce-k-o)/res), *((ce+k-o)/res)], fill=m)
        cen.append(ce)
    raya = lambda a, b, w, f=4: D.polygon(P([a+(q_ := np.array([-(b-a)[1], (b-a)[0]])/max(1e-6, np.hypot(*(b-a)))*w/2), b+q_, b-q_, a-q_]), fill=f)
    cruce = [q for q, t in NOD]
    for v in V:                                                     # ejes y bordes
        if v["hw"] not in ("trunk", "secondary", "tertiary", "trunk_link") or v["rot"]: continue
        for k in range(0, len(v["q"])-1):
            m = v["q"][k]
            if cruce and min(np.hypot(*(np.array(cruce)-m).T)) < 5: continue
            if v["m"][k] > 2.7 and not v["un"] and k % 4 < 2: raya(m, v["q"][k+1], .13)
            if v["ref"] and v["m"][k] > 2.5:
                for sg in (1, -1): raya(m+v["nn"][k]*sg*(v["m"][k]-.35), v["q"][k+1]+v["nn"][k+1]*sg*(v["m"][k+1]-.35), .13)
    for t in cebreados():                                             # triangulos pintados que separan los carriles
        m = Image.new("L", (n, n)); ImageDraw.Draw(m).polygon(P(t), fill=1); m = np.array(m, bool); j, i = np.nonzero(m)
        if len(i) < 50: continue
        g = np.ptp(np.array(t), 0); d = (np.array(t[2])-(np.array(t[0])+t[1])/2); d /= np.hypot(*d); s = (i*d[0]+j*d[1])*res; k = (s % 1.5) < .55; A = np.array(im); A[j[k], i[k]] = 4; im.paste(Image.fromarray(A))
    for q, t in NOD:
        if not np.all(np.abs(q-c) < r): continue
        d = [(np.hypot(*(v["q"]-q).T).min(), i_) for i_, v in enumerate(V) if v["hw"] not in ("pedestrian", "track")]
        if not d or min(d)[0] > 6: continue
        v = V[min(d)[1]]; k = int(np.hypot(*(v["q"]-q).T).argmin()); g, nn, w, m = v["g"][k], v["nn"][k], v["m"][k], v["q"][k]
        if t["highway"] == "crossing":
            for u in np.arange(-w+.25, w-.2, 1.): raya(m+nn*(u+.25)-g*2, m+nn*(u+.25)+g*2, .5)
        elif t["highway"] == "stop":
            raya(m-nn*w, m, .45); [raya(m-nn*(w/2+u)-g*2.2, m-nn*(w/2+u)-g*4.2, .22) for u in (-.75, -.25, .25, .75)]
        else:
            for u in np.arange(-w+.2, 0, .8): raya(m+nn*u, m+nn*(u+.45), .4)
    return np.array(im), o
_an = None
def anillos():
    """Rotondas: junta los tramos junction=roundabout que se tocan y ajusta un circulo."""
    global _an
    if _an is None:
        R = [v["p"] for v in VIAS if v["rot"]]; G = []
        for p in R:
            t = [g for g in G if min(np.hypot(*(a-b)) for q in g for a in (q[0], q[-1]) for b in (p[0], p[-1])) < .5]
            G = [g for g in G if not any(g is x for x in t)]
            G.append(sum(t, [])+[p])
        _an = []
        for g in G:
            q = np.vstack(g); a = np.c_[2*q, np.ones(len(q))]
            if len(np.unique(q.round(1), axis=0)) < 4: continue
            s = np.linalg.lstsq(a, (q**2).sum(1), rcond=None)[0]; ra = np.sqrt(max(0, s[2]+s[:2]@s[:2]))
            if 5 < ra < 60: _an.append((s[:2], ra))
    return _an
def terreno(M):
    n = 500; e = np.linspace(0, L, n+1); X, Y = np.meshgrid(e+X0[0], e+X0[1]); Q = np.dstack([X, Y, alt(np.dstack([X, Y]))]); g = np.gradient(Q[..., 2], L/n); N = np.dstack([-g[1], -g[0], np.ones_like(X)])
    f = lambda A: np.concatenate([np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:]], 2).reshape(-1, 3, 3), np.stack([A[:-1, :-1], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, 3, 3)])
    s = np.minimum(nd.gaussian_filter(F1, (5, 5, 0))[3::6, 3::6], .72)**1.6*np.array((1., .93, .82)); M.tri(f(Q), 0, np.concatenate([s.reshape(-1, 3)]*2), n=f(N))

# --- lo reconocible: posiciones medidas en la foto aerea; alturas, estimadas a ojo por las fotos ------
CENTROS = [(ll(41.05143, -.12699), 'fuente'), (ll(41.05205, -.1375), 'ladrillo')]
PC, TO, SM_ = ll(41.05143, -.12699), ll(41.05225, -.12615), ll(41.0510, -.1325)
en = lambda c, x, y, k: c+np.array([x, -y])*k                        # pixel de la foto -> metros
def cebreados():
    f = lambda *q: [en(PC, x-450, y-450, 76/900) for x, y in q]
    return [f((285, 520), (335, 578), (160, 665)), f((556, 548), (478, 602), (582, 668)), f((457, 180), (424, 268), (468, 268)), f((388, 618), (345, 652), (425, 662))]
def senal(M, p, d, tipo):
    """d: hacia donde mira. Ceda, stop, paso de peatones y rotonda."""
    z = alt(p); M.caja(p, 1, 0, .07, .07, z-.2, z+2.2, 3, (.5, .5, .5)); a = np.array([-d[1], d[0]]); c = np.array([*p, z+2.5])+np.array([*d, 0])*.06
    def disco(n, r, col, g=0, e=0.):
        t = np.arange(n+1)*2*np.pi/n+g; q = c+np.array([*d, 0])*e+np.outer(np.cos(t)*r, [*a, 0])+np.outer(np.sin(t)*r, [0, 0, 1]); M.tri([[c+np.array([*d, 0])*e, q[i], q[i+1]] for i in range(n)], 3, col); M.tri([[c-np.array([*d, 0])*.05, q[i+1], q[i]] for i in range(n)], 3, (.5, .5, .5))
    R_, W_, B_ = (.70, .05, .06), (.92, .92, .92), (.05, .18, .55)
    if tipo == "stop": disco(8, .42, W_, np.pi/8); disco(8, .38, R_, np.pi/8, .02); [M.pared(c[:2]+np.array(d)*.05+a*x, c[:2]+np.array(d)*.05+a*(x+.1), c[2]-.09, c[2]+.09, 3, W_) for x in (-.27, -.12, .03, .18)]
    elif tipo == "ceda": disco(3, .55, R_, -np.pi/2); disco(3, .34, W_, -np.pi/2, .02)
    elif tipo == "paso": disco(4, .45, B_, np.pi/4); disco(3, .30, W_, np.pi/2, .02)
    else: disco(20, .33, B_); disco(20, .2, W_, 0, .02); disco(20, .12, B_, 0, .04)
def bandera(M, p, H=16.):
    z = alt(p); M.caja(p, 1, 0, .22, .22, z-.3, z+H, 3, (.85, .85, .85)); n, w, a = 16, 5.4, 3.6; x = np.linspace(0, w, n+1); y = .32*np.sin(x*1.9)*x/w*1.4; d = np.array([.62, -.78]); e = np.array([-d[1], d[0]])
    P = p+np.outer(x, d)+np.outer(y, e)
    for i in range(n):
        for z0, z1, c in ((0, .25, (.62, .03, .05)), (.25, .75, (.95, .70, .05)), (.75, 1, (.62, .03, .05))): h0 = z+H-a-.1-.10*x[i]; M.pared(P[i], P[i+1], h0+z0*a, h0+z1*a, 3, c); M.pared(P[i+1], P[i], h0+z0*a, h0+z1*a, 3, c)
def toros(M):
    c = en(TO, -10, 10, .2333); z = float(max(alt(c+k*np.stack([np.cos(t_ := np.linspace(0, 6.28, 40)), np.sin(t_)], 1)).max() for k in (0, 7, 14, 20)))+.05; t = np.linspace(0, 2*np.pi, 73); u = np.stack([np.cos(t), np.sin(t)], 1); W_ = h("EFEDE8")
    anillo = lambda r0, z0, r1, z1, k, col: [M.tri([[*(c+u[i]*r0), z0], [*(c+u[i]*r1), z1], [*(c+u[i+1]*r1), z1], [*(c+u[i]*r0), z0], [*(c+u[i+1]*r1), z1], [*(c+u[i+1]*r0), z0]], k, col) for i in range(72)]
    for i in range(72): M.pared(c+u[i]*29.6, c+u[i+1]*29.6, z-4, z+6.5, 3, W_); M.pared(c+u[i+1]*19.8, c+u[i]*19.8, z, z+1.4, 3, (.45, .12, .08))
    anillo(28.9, z+6.5, 29.6, z+6.5, 3, W_); anillo(25.4, z+5.2, 28.9, z+6.3, 2, (.50, .46, .42)); anillo(0, z+.05, 19.8, z+.05, 3, h("D9C39A"))
    for k in range(6): r = 19.8+k*.95; anillo(r, z+1.4+k*.62, r+.95, z+1.4+k*.62, 3, (.55, .53, .50)); [M.pared(c+u[i+1]*(r+.95), c+u[i]*(r+.95), z+1.4+k*.62, z+2.02+k*.62, 3, (.44, .42, .40)) for i in range(72)]
    d = np.array([-115., 55.]); d /= np.hypot(*d); a = np.array([-d[1], d[0]]); f = c+d*31.6; q = lambda x, y, e=0.: np.array([*(f+a*x+d*e), z+y])
    M.caja(f-d*1.6, *d, 3.2, 9, z-4, z+6.6, 3, W_)
    for sg, e in ((1, 0.), (-1, -3.2)):                               # hastial escalonado
        for i in range(4): x0, y1 = 4.5-i*1.05, 7.5+i*.95; v = [q(-x0, 6.5, e), q(x0, 6.5, e), q(x0, y1, e), q(-x0, y1, e)]; M.tri([v[0], v[1], v[2], v[0], v[2], v[3]] if sg > 0 else [v[0], v[2], v[1], v[0], v[3], v[2]], 3, W_)
    for i in range(4): M.caja(f-d*1.6, *d, 3.2, 2*(4.5-i*1.05), z+6.5+i*.95, z+7.5+i*.95, 3, W_)
    for x in (-4.6, 4.6): M.caja(f+a*x-d*.4, *d, 1.3, 1.3, z-3, z+8.6, 3, W_); M.caja(f+a*x-d*.4, *d, 1.5, 1.5, z+8.6, z+9., 3, (.62, .20, .14))
    def arco(x, y, w, al, col, e):
        s = np.linspace(0, np.pi, 9); p = [q(x-w, y, e), q(x+w, y, e)]+[q(x+w*np.cos(k), y+al+w*np.sin(k), e) for k in s]; M.tri([[p[0], p[i], p[i+1]] for i in range(1, len(p)-1)], 3, col)
    for x, y, w, al in ((0, -.2, 1.45, 2.4), (-2.9, 1.6, .55, 1.1), (2.9, 1.6, .55, 1.1), (-2.9, 4.6, .5, .7), (2.9, 4.6, .5, .7), (0, 4.8, .55, .8)): arco(x, y, w+.28, al, (.60, .17, .12), .04); arco(x, y, w, al, (.36, .10, .08) if y < 0 else (.16, .17, .2), .07)
def iglesia(M): __import__("portadas").iglesia(M)
def hospital(M):
    g = next(e["geometry"] for e in J("data/osm/reconocible.json") if e.get("tags", {}).get("name") == "Nuevo Hospital de Alcañiz" and e["tags"].get("building")); p = np.array([ll(q["lat"], q["lon"]) for q in g])[:-1]; p = p if area(p) > 0 else p[::-1]; z = alt(p.mean(0)); H = 4*3.4+.6
    M.tri([[[*p[i], z+H] for i in t] for t in orejas(p)], 3, (.86, .86, .85))
    for a, b in zip(p, np.roll(p, -1, 0)): l = np.hypot(*(b-a)); M.tri([[*a, z-5], [*b, z-5], [*b, z+H], [*a, z-5], [*b, z+H], [*a, z+H]], 1, (.80, .79, .76), [(0, -5), (l, -5), (l, H), (0, -5), (l, H), (0, H)], c2=(.35, .42, .48), c3=(.7, .7, .68), d=(l, 4, 11, 1))
def farola(M, p, d, z=None):
    z = alt(p); M.caja(p, 1, 0, .16, .16, z-.2, z+8, 3, (.30, .32, .34)); M.caja(p+d*.9, *d, 1.9, .12, z+7.9, z+8.02, 3, (.30, .32, .34)); M.caja(p+d*1.8, *d, .7, .3, z+7.78, z+7.92, 3, (.75, .75, .72))
def mobiliario(M, c, r=230):
    for v in VIAS:
        if v["hw"] not in ("trunk", "secondary", "tertiary") or v["rot"] or np.hypot(*(v["q"]-c).T).min() > r: continue
        for k in range(6, len(v["q"])-6, 14):
            sg = 1 if (k//14) % 2 else -1
            if v["m"][k] > 2: p = v["q"][k]+v["nn"][k]*sg*(v["m"][k]+.6); farola(M, p, -v["nn"][k]*sg) if not hay(p) else None
    for q, t in NOD:
        if np.hypot(*(q-c)) > r: continue
        V = [(np.hypot(*(v["q"]-q).T).min(), i) for i, v in enumerate(VIAS) if v["hw"] not in ("pedestrian", "track", "service")]; e, i = min(V)
        if e > 5: continue
        v = VIAS[i]; k = int(np.hypot(*(v["q"]-q).T).argmin()); g, nn, m, w = v["g"][k], v["nn"][k], v["q"][k], v["m"][k]
        if t["highway"] == "crossing": [senal(M, m+nn*s*(w+.7)+g*s*2.3, g*s, "paso") for s in ((-1,) if v["un"] else (-1, 1))]
        else: senal(M, m-nn*(w+.6), -g, "stop" if t["highway"] == "stop" else "ceda")

def _obj(v): o = np.empty(len(v), object); o[:] = list(v); return o
def guardado(nombre, f):
    """Lo que tarda se guarda; se rehace si cambia este archivo."""
    import os; r = f"salida/replica/{nombre}.npy"
    if not os.path.exists(r) or os.path.getmtime(r) < os.path.getmtime(__file__): t = f"{r[:-4]}_{os.getpid()}.npy"; np.save(t, _obj(f()), allow_pickle=True); os.replace(t, r)      # entero o nada
    return np.load(r, allow_pickle=True)
def ciudad():
    M = Malla(); terreno(M); edificios(M); toros(M); iglesia(M); hospital(M); return M.junta()
if __name__ == "__main__":                                           # prepara lo que comparten todas las vistas
    {"ciudad": lambda: guardado("ciudad", ciudad), "suelo": lambda: guardado("suelo", lambda: suelo((0, 0), 1390, .5))}[sys.argv[1]]()
