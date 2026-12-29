"""Convierte los edificios reales en modelos del juego, uno por manzana del Catastro. -> salida/replica/modelos.bin y colocacion.json
Cerca: ventanas hundidas, balcones y aleros. Lejos: pared con ventanas dibujadas. Uso: python scripts/replica/fabrica.py x y radio   (m desde la Plaza de España)"""
import sys, json, struct, numpy as np
sys.path[:0] = ["scripts/replica"]; import escena as e, monumentos
from texturas import HUECOS
MAT = ["enlucido", "piedra", "teja", "huecos", "barandilla", "lejos"]; EN, PI, TE, HU, BA, LE = range(6)
R_, PB, H = .16, 3.7, 3.05                                          # hondo de la ventana, planta baja y planta
class Pieza:
    def __init__(s, o): s.o, s.q, s.c = o, {}, []                    # c: cajas de choque (choque.py)
    def quad(s, m, P, uv, c):
        """Cuatro puntos (x este, y norte, z alto) en sentido contrario al reloj vistos desde fuera."""
        s.q.setdefault(m, []).append((np.asarray(P, float), np.asarray(uv, float), c, (0, 1, 2, 0, 2, 3)))
    def tri(s, m, P, uv, c): s.q.setdefault(m, []).append((np.asarray(P, float), np.asarray(uv, float), c, (0, 1, 2)))
    def bytes(s):
        o, n = b"", 0
        for m, L in s.q.items():
            for i in range(0, len(L), 16000):
                T = L[i:i+16000]; P = np.vstack([t[0] for t in T])-s.o; P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1); N = []; I = []; k = 0      # al juego: x este, y arriba, z sur
                for p, _, _, t in T:
                    v = np.cross(p[1]-p[0], p[2]-p[0]); v = v/(np.linalg.norm(v)+1e-12); N += [(v[0], v[2], -v[1])]*len(p); I += [k+a for a in t]; k += len(p)
                UV = np.vstack([t[1] for t in T]); C = np.vstack([np.tile(np.append(np.clip(np.asarray(t[2])*128, 0, 255), 255), (len(t[0]), 1)) for t in T]).astype(np.uint8)
                o += struct.pack("<3i", m, len(P), len(I)//3)+np.hstack([P, np.array(N), UV]).astype("<f4").tobytes()+C.tobytes()+np.array(I, "<u2").tobytes(); n += 1
        return struct.pack("<i", n)+o, sum(len(t[3])//3 for L in s.q.values() for t in L)
LIN = lambda c, g=1.9: np.asarray(c, float)**g/.72                   # el juego multiplica en luz lineal; las texturas lisas tienen 0,86 de media (0,72 en lineal)
NH = len(HUECOS)
def hueco(M, P, d, f, u0, u1, z0, z1, tipo, w, cerca):
    i = HUECOS.index(tipo); uv = [((i+.02)/NH, .98), ((i+.98)/NH, .98), ((i+.98)/NH, .02), ((i+.02)/NH, .02)]; a = lambda u, z, h=0.: np.array([*(P+d*u-f*h), z])
    M.quad(HU, [a(u0, z0, R_), a(u1, z0, R_), a(u1, z1, R_), a(u0, z1, R_)], uv, (1, 1, 1)); s = [(0, 0), (.05, 0), (.05, 1), (0, 1)]; w2 = np.asarray(w)*.9
    M.quad(EN, [a(u0, z0), a(u0, z0, R_), a(u0, z1, R_), a(u0, z1)], s, w2); M.quad(EN, [a(u1, z0, R_), a(u1, z0), a(u1, z1), a(u1, z1, R_)], s, w2)
    M.quad(EN, [a(u0, z1, R_), a(u1, z1, R_), a(u1, z1), a(u0, z1)], s, w2)
    if z0 > .1: M.quad(EN, [a(u0, z0), a(u1, z0), a(u1, z0, R_), a(u0, z0, R_)], s, (.95, .92, .86))
def liso(M, m, P, d, u0, u1, z0, z1, c, k=3.):
    if u1-u0 < .01 or z1-z0 < .01: return
    a = lambda u, z: np.array([*(P+d*u), z]); M.quad(m, [a(u0, z0), a(u1, z0), a(u1, z1), a(u0, z1)], [(u0/k, -z0/k), (u1/k, -z0/k), (u1/k, -z1/k), (u0/k, -z1/k)], c)
def fachada(M, P, Q, z0, n, H_, s, est, w, w2, w3):
    l = np.hypot(*(Q-P)); d = (Q-P)/l; f = np.array([d[1], -d[0]]); az = lambda i, t: (lambda x: x-np.floor(x))(np.sin(i*12.9898+t*78.233+s*37.719)*43758.5453)
    Pz = lambda u0, u1, a, b, c: liso(M, EN, P, d, u0, u1, z0+a, z0+b, c)
    if est == 2 or l < 1.4: liso(M, PI if est == 2 else EN, P, d, 0, l, z0-4, z0+H_, w, 3.6 if est == 2 else 3.); return
    if est == 4:                                                    # cristal: Plaza Constitucion
        Pz(0, l, -4, .9, w2); Pz(0, l, H_-.5, H_, w2); k = max(1, round(l/1.6)); i = HUECOS.index("cristal")
        for j in range(k): a = lambda u, z: np.array([*(P+d*u), z]); u0, u1 = l*j/k, l*(j+1)/k; M.quad(HU, [a(u0, z0+.9), a(u1, z0+.9), a(u1, z0+H_-.5), a(u0, z0+H_-.5)], [(i/NH, 1), ((i+1)/NH, 1), ((i+1)/NH, 0), (i/NH, 0)], (1, 1, 1))
        return
    k = max(1, round(l/3.1)); b = l/k; pisos = n if n > 1 and est != 3 else 1; Pz(0, l, -4, 0, w3*.8)
    for i in range(k):
        c = (i+.5)*b; r = az(i, 7)
        if est == 3: Pz(i*b, (i+1)*b, 0, H_, w); continue
        t, h_, g = (("garaje", "garaje", "garaje_madera")[int(az(i, 8)*3)], 2.7, min(1.25, b/2-.25)) if r < .28 and pisos > 1 else (("escaparate", "banco", "toldo")[int(az(i, 9)*3)], 2.75, min(1.15, b/2-.25)) if r < .45 and pisos > 1 else (("puerta", "puerta_hierro", "portal")[int(az(i, 10)*3)], 2.35, .5) if r < .75 or pisos == 1 and r < .9 else ("reja", 2.2, .5) if pisos > 1 else (None, 0, 0)
        cb = w3 if pisos > 1 else w; alto = PB if pisos > 1 else H_
        if t: hueco(M, P, d, f, c-g, c+g, z0, z0+h_, t, cb, 1); Pz(i*b, c-g, 0, alto, cb); Pz(c+g, (i+1)*b, 0, alto, cb); Pz(c-g, c+g, h_, alto, cb)
        else: Pz(i*b, (i+1)*b, 0, alto, cb)
        col = w2 if est == 1 and az(i, 3) < .5 else w; bal = az(i, 5) < .45 and b > 2
        g = min(.7 if bal else .6, b/2-.2); top = PB+(pisos-1)*H
        if pisos > 1: Pz(i*b, c-g, PB, top, col); Pz(c+g, (i+1)*b, PB, top, col); y0 = PB      # machones enteros, de abajo arriba
        for p in range(pisos-1):
            y = PB+p*H; a0, a1 = (.05, 2.25) if bal else (.95, 2.15); q = az(i, p+20)
            t = ("balconera" if q < .5 else "balconera_persiana") if bal else ("ventana" if q < .25 else "contraventana" if q < .35 else "ventana_media" if q < .8 else "persiana")
            hueco(M, P, d, f, c-g, c+g, z0+y+a0, z0+y+a1, t, col, 1); Pz(c-g, c+g, y0, y+a0, col); y0 = y+a1
            if bal: balcon(M, P+d*c, d, f, min(2.3, b-.3), z0+y, col)
        if pisos > 1: Pz(c-g, c+g, y0, top, col); Pz(i*b, (i+1)*b, top, H_, w)
def balcon(M, c, d, f, l, z, w):
    v = .85; a = lambda u, h, zz: np.array([*(c+d*u+f*h), zz]); u = l/2; g = .14; s = [(0, 0), (.7, 0), (.7, .05), (0, .05)]; w = np.asarray(w)*.92
    M.quad(EN, [a(-u, v, z-g), a(u, v, z-g), a(u, v, z), a(-u, v, z)], s, w); M.quad(EN, [a(-u, 0, z-g), a(-u, v, z-g), a(-u, v, z), a(-u, 0, z)], s, w); M.quad(EN, [a(u, v, z-g), a(u, 0, z-g), a(u, 0, z), a(u, v, z)], s, w)
    M.quad(EN, [a(-u, v, z), a(u, v, z), a(u, 0, z), a(-u, 0, z)], [(0, 0), (.7, 0), (.7, .3), (0, .3)], (.62, .52, .45)); M.quad(EN, [a(-u, 0, z-g), a(u, 0, z-g), a(u, v, z-g), a(-u, v, z-g)], s, w*.8)
    for A, B, L in ((a(-u, v-.03, z), a(u, v-.03, z), l), (a(-u, 0, z), a(-u, v-.03, z), v), (a(u, v-.03, z), a(u, 0, z), v)):
        P = [A, B, B+(0, 0, 1.), A+(0, 0, 1.)]; uv = [(0, .98), (L, .98), (L, .01), (0, .01)]; M.quad(BA, P, uv, (.9, .9, .9)); M.quad(BA, [P[1], P[0], P[3], P[2]], [uv[1], uv[0], uv[3], uv[2]], (.9, .9, .9))
def alero(M, P, Q, zp, zq, c):
    l = np.hypot(*(Q-P)); d = (Q-P)/l; f = np.array([d[1], -d[0]])*.38; g = .13; p = lambda A, z, h: np.array([*(A+f*h), z]); s = [(0, 0), (l/3, 0), (l/3, .05), (0, .05)]
    M.quad(EN, [p(P, zp-g, 1), p(Q, zq-g, 1), p(Q, zq, 1), p(P, zp, 1)], s, (.84, .78, .68)); M.quad(EN, [p(P, zp-g, 0), p(Q, zq-g, 0), p(Q, zq-g, 1), p(P, zp-g, 1)], s, (.72, .66, .57)); M.quad(TE, [p(P, zp+.01, 1), p(Q, zq+.01, 1), p(Q, zq+.01, 0), p(P, zp+.01, 0)], [(0, .2), (l/2, .2), (l/2, 0), (0, 0)], c)
def tejado(r, p, n, H_):
    """Color de la foto aerea y pendiente, igual que en la simulacion."""
    c = p.mean(0); i, j = e.px(p).T; k = e.Image.new("L", (int(np.ptp(i))+1, int(np.ptp(j))+1)); e.ImageDraw.Draw(k).polygon([(int(a), int(b)) for a, b in zip(i-i.min(), j-j.min())], fill=1, outline=1)
    t = np.median(e.F1[j.min():j.max()+1, i.min():i.max()+1][np.array(k) > 0], 0); teja = t[0] > t[2]*1.12 and n < 7; t = t*max(1., .42/max(.05, t.mean())); t = np.clip(t, .12, .85)**1.7*np.array((1., .93, .88))
    a = np.radians(np.arange(0, 180, 5)); ej = np.stack([np.cos(a), np.sin(a)], 1); pr = (p-c)@ej.T; g = int(np.argmin(np.ptp(pr, 0))); W = np.ptp(pr[:, g]); return t, teja, c, ej[g], (pr[:, g].max()+pr[:, g].min())/2, W, .32 if teja and W < 22 else .12 if teja else 0
def edificio(L0, L1, r, ed, n, q):
    p = q[0]; s = (int(r[:7]) if r[:7].isdigit() else sum(map(ord, r))) % 997; z0 = float(np.median(e.alt(p))); v = e.VISTO.get(r); G = e.GAMA; h = e.h
    w, w2, w3, est = (h(v[0]), h(v[1]), h(v[2]), v[3]) if v else (G[s % 10], G[(s*7) % 10], G[(s*3) % 10], 3 if ed["uso"][:3] in ("ind", "agr") and n < 3 else int(s % 5 == 0 and n > 3)); w, w2, w3 = map(LIN, (w, w2, w3))
    H_ = e.ALTO.get(r, n*H+.65 if n > 1 else 3.6 if est != 3 else 6.); z1 = z0+H_; t, teja, c, D, mid, W, pen = tejado(r, p, n, H_); za = lambda x: z1+pen*(W/2-np.abs((x-c)@D-mid)); E_ = np.array([-D[1], D[0]]); T = [np.array([p[a] for a in x]) for x in e.orejas(p)]; t = LIN(t, 1.35)
    for x in T:
        l = (x-c)@D-mid
        for sg in (1, -1) if pen else (0,):
            o = []
            for a in range(3):
                b = (a+1) % 3
                if l[a]*sg >= 0: o.append(x[a])
                if sg and l[a]*l[b] < 0: o.append(x[a]+(x[b]-x[a])*l[a]/(l[a]-l[b]))
            for a in range(1, len(o)-1):
                X = np.array([o[0], o[a], o[a+1]]); uv = np.stack([(X-c)@E_/2., ((X-c)@D-mid)*(sg or 1)/2.4], 1)
                for M in (L0, L1): M.tri(TE if teja else EN, np.c_[X, za(X)], uv, t)
    for a in q:
        for i in range(len(a)):
            P, Q = a[i], a[(i+1) % len(a)]; l = np.hypot(*(Q-P))
            if l < .15: continue
            d = (Q-P)/l; f = np.array([d[1], -d[0]]); libre = not e.hay((P+Q)/2+f); lp, lq = (P-c)@D-mid, (Q-c)@D-mid; medio = [P+(Q-P)*lp/(lp-lq)] if pen and lp*lq < 0 else []
            ciego = LIN((.62, .52, .42)); col = w if libre else ciego
            if libre and l > .3: L0.c.append([*map(float, (P+Q)/2-f*.25), z0+1, *map(float, d), l, 10., .5])
            patio = libre and PATIO[tuple(np.clip(e.px((P+Q)/2+f, .5), 0, 5999)[::-1])]      # patio interior: no se ve desde la calle
            if patio and est in (0, 1) and n > 1: a_ = lambda u, z: np.array([*(P+d*u), z]); k = max(1, round(l/3.1)); L0.quad(LE, [a_(0, z0), a_(l, z0), a_(l, z1), a_(0, z1)], [(0, n), (k, n), (k, 0), (0, 0)], w); liso(L0, EN, P, d, 0, l, z0-4, z0, w3)
            elif libre: fachada(L0, P, Q, z0, n, H_, s, est, w, w2, w3)
            else: liso(L0, EN, P, d, 0, l, z0-4, z1, ciego)
            if libre and est in (0, 1) and n > 1: a_ = lambda u, z: np.array([*(P+d*u), z]); k = max(1, round(l/3.1)); L1.quad(LE, [a_(0, z0), a_(l, z0), a_(l, z1), a_(0, z1)], [(0, n), (k, n), (k, 0), (0, 0)], w); liso(L1, EN, P, d, 0, l, z0-4, z0, w3)
            else: liso(L1, PI if est == 2 and libre else EN, P, d, 0, l, z0-4, z1, col)
            pts = [P]+medio+[Q]                                      # hastial: lo que sube hasta el tejado
            for A, B in zip(pts, pts[1:]):
                hA, hB = float(za(A)), float(za(B)); m = PI if est == 2 and libre else EN; g = np.hypot(*(B-A))/3
                for M in (L0, L1):
                    if max(hA, hB) > z1+.02: M.quad(m, [[*A, z1], [*B, z1], [*B, hB], [*A, hA]], [(0, 0), (g, 0), (g, -(hB-z1)/3), (0, -(hA-z1)/3)], col)
                if libre and teja and est != 3 and l > 1.4: alero(L0, A, B, hA, hB, t)
_l, _n = e.nd.label(~e.EDI); _v = np.zeros(_n+1, bool)
for _c in e.VIAS:
    if _c["hw"] not in ("track", "service"): _i = np.clip(e.px(_c["q"], .5), 0, 5999); _v[np.unique(_l[_i[:, 1], _i[:, 0]])] = True
PATIO = ~_v[_l] & ~e.EDI
def grupos(x, y, R):
    E, G, C = {}, {}, np.array([x, y])
    for r, ed, n, q in e.B:
        if r != e.TOROS and not monumentos.es_torre(q[0].mean(0)): E.setdefault(r, []).append((r, ed, n, q))          # un edificio nunca se reparte entre dos modelos
    for r, L in E.items():
        c = np.vstack([q[0] for *_, q in L]).mean(0)
        if np.hypot(*(c-C)) < R: G.setdefault("alc_"+r[:5].lower(), []).append((c, L))
    # las parcelas rusticas empiezan todas igual (44013): si una "manzana" es muy grande se parte en cuadros de 120 m, cada uno con su numero
    o = {}; B36 = "0123456789abcdefghijklmnopqrstuvwxyz"
    for k, L in G.items():
        if np.ptp([c for c, _ in L], 0).max() < 150: o[k] = [x_ for _, l in L for x_ in l]; continue
        T = {}
        for c, l in L: T.setdefault(tuple(np.floor(c/120).astype(int)), []).extend(l)
        for i, v in enumerate(sorted(T)): o[f"{k}{B36[i//36]}{B36[i%36]}"] = T[v]
    return o
def empaqueta(nom, A, L0, L1, n):
    b0, t0 = L0.bytes(); b1, t1 = L1.bytes(); o = L0.o
    return struct.pack("<i", len(nom))+nom.encode()+struct.pack("<i", 2)+b0+b1, dict(t=nom, x=float(o[0]), y=float(o[2]), z=float(-o[1]), r=float(np.hypot(*(A-o[:2]).T).max()), edificios=n, tri=[t0, t1], c=L0.c)
def origen(A): c = (A.min(0)+A.max(0))/2; return np.array([*c, float(np.median(e.alt(A)))])
def manzana(a):
    nom, L = a[0], _G[a[0]]; A = np.vstack([q[0] for *_, q in L]); o = origen(A); L0, L1 = Pieza(o), Pieza(o)
    for x in L: edificio(L0, L1, *x)
    return empaqueta(nom, A, L0, L1, len({x[0] for x in L}))
def hito(nom, f):
    """Los que tienen forma propia: los mismos de la simulacion (escena.py)."""
    M = e.Malla(); f(M); T, N, U, K, C, *_ = M.junta(); A = T[..., :2].reshape(-1, 2); o = origen(A); L = Pieza(o); q = {1: LE if nom == "alc_hospital" else PI, 2: TE}
    for t, u, k, c in zip(T, U, K, C):
        n = np.cross(t[1]-t[0], t[2]-t[0]); m = q.get(int(k), EN)
        if np.linalg.norm(n) < 1e-6: continue
        if abs(n[2]) > .5*np.linalg.norm(n): uv = t[:, :2]/2.
        else: d = np.array([-n[1], n[0]])/np.hypot(n[0], n[1]); uv = np.stack([t[:, :2]@d/3., -t[:, 2]/3.], 1)
        if m == LE: uv = np.stack([u[:, 0]/3.1, -u[:, 1]/3.4], 1)
        L.tri(m, t, uv, LIN(c, 1.6))
    vis = set()
    for t in T:                                                      # choque: las caras de pie que llegan al suelo
        n = np.cross(t[1]-t[0], t[2]-t[0]); g = np.linalg.norm(n)
        if g < 1e-6 or abs(n[2]) > .4*g or t[:, 2].min() > e.alt(t[:, :2]).min()+2.5: continue
        d = np.array([-n[1], n[0]])/np.hypot(n[0], n[1]); u = t[:, :2]@d; c = t[:, :2].mean(0); c = c+d*((u.max()+u.min())/2-c@d); l = u.max()-u.min(); k = (*np.round(c*2).astype(int), round(l*2))
        if l > .4 and k not in vis: vis.add(k); z0, z1 = t[:, 2].min()-1, max(t[:, 2].max(), t[:, 2].min()+1.); L.c.append([*map(float, c), float(z0+z1)/2, *map(float, d), float(l), float(z1-z0), .4])
    return empaqueta(nom, A, L, L, 1)
def _ini(*a): global _G; _G = grupos(*a)
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    a = tuple(map(float, sys.argv[1:4])); _ini(*a); K = sorted(_G, key=lambda k: -len(_G[k]))
    with ProcessPoolExecutor(8, initializer=_ini, initargs=a) as p: R = list(p.map(manzana, [(k,) for k in K], chunksize=4))
    R += [hito(n, f) for n, f, c in (("alc_toros", e.toros, e.TO), ("alc_iglesia", e.iglesia, e.SM_), ("alc_hospital", e.hospital, e.ll(41.05898, -.13164)), ("alc_corcho", monumentos.torreones, (-272, 27)), ("alc_fuente72", monumentos.fuente72, monumentos.FU)) if np.hypot(*(c-np.array(a[:2]))) < a[2]]
    out, col = zip(*R); tt = np.sum([c["tri"] for c in col], 0); assert len({c["t"] for c in col}) == len(col) and max(len(c["t"]) for c in col) <= 12, "nombres"
    mal = [(c["t"], round(c["r"])) for c in col if c["r"] > 260 and c["edificios"] > 1]; assert not mal, f"modelos demasiado grandes: {mal}"
    json.dump({c["t"]: c.pop("c") for c in col}, open("salida/replica/cajas.json", "w"))
    n = len({r for L in _G.values() for r, *_ in L}); assert sum(len({x[0] for x in L}) for L in _G.values()) == n, "un edificio esta en dos modelos"
    open("salida/replica/modelos.bin", "wb").write(struct.pack("<i", len(MAT))+b"".join(struct.pack("<i", len(x))+x.encode() for x in MAT)+struct.pack("<i", len(out))+b"".join(out)); json.dump(col, open("salida/replica/colocacion.json", "w"), indent=0)
    print(len(out), "modelos,", sum(c["edificios"] for c in col), "edificios; triangulos cerca y lejos:", tt.tolist(), "; el mayor:", max(c["tri"][0] for c in col), "; radio maximo", round(max(c["r"] for c in col)), "; MB", round(sum(map(len, out))/1e6))
