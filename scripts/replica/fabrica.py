"""Convierte los edificios reales en modelos del juego, uno por manzana del Catastro. -> salida/replica/modelos.bin y colocacion.json
Cerca: ventanas hundidas, balcones y aleros. Lejos: pared con ventanas dibujadas. Uso: python scripts/replica/fabrica.py x y radio   (m desde la Plaza de España)"""
import os, sys, json, struct, numpy as np
sys.path[:0] = ["scripts/replica"]; import escena as e, monumentos, portadas, tiendas, gasolineras, propios
from fachada import RO, EN, PI, TE, HU, BA, LE, MAT, PB, H, LIN, Pieza, Muro, fachada
liso = lambda M, m, P, d, u0, u1, z0, z1, c, k=3.: Muro(M, P, P+d*max(u1, .01)).liso(m, u0, u1, z0, z1, c, k)
def alero(M, P, Q, zp, zq, c):
    l = np.hypot(*(Q-P)); d = (Q-P)/l; f = np.array([d[1], -d[0]])*.38; g = .13; p = lambda A, z, h: np.array([*(A+f*h), z]); s = [(0, 0), (l/3, 0), (l/3, .05), (0, .05)]
    M.quad(EN, [p(P, zp-g, 1), p(Q, zq-g, 1), p(Q, zq, 1), p(P, zp, 1)], s, (.84, .78, .68)); M.quad(EN, [p(P, zp-g, 0), p(Q, zq-g, 0), p(Q, zq-g, 1), p(P, zp-g, 1)], s, (.72, .66, .57)); M.quad(TE, [p(P, zp+.01, 1), p(Q, zq+.01, 1), p(Q, zq+.01, 0), p(P, zp+.01, 0)], [(0, .2), (l/2, .2), (l/2, 0), (0, 0)], c)
def tejado(r, p, n, H_):
    """Color de la foto aerea y pendiente, igual que en la simulacion."""
    c = p.mean(0); i, j = e.px(p).T; k = e.Image.new("L", (int(np.ptp(i))+1, int(np.ptp(j))+1)); e.ImageDraw.Draw(k).polygon([(int(a), int(b)) for a, b in zip(i-i.min(), j-j.min())], fill=1, outline=1)
    t = np.median(e.F1[j.min():j.max()+1, i.min():i.max()+1][np.array(k) > 0], 0); teja = t[0] > t[2]*1.12 and n < 7; t = t*max(1., .42/max(.05, t.mean())); t = np.clip(t, .12, .85)**1.7*np.array((1., .93, .88))
    a = np.radians(np.arange(0, 180, 5)); ej = np.stack([np.cos(a), np.sin(a)], 1); pr = (p-c)@ej.T; g = int(np.argmin(np.ptp(pr, 0))); W = np.ptp(pr[:, g]); return t, teja, c, ej[g], (pr[:, g].max()+pr[:, g].min())/2, W, .32 if teja and W < 22 else .12 if teja else 0
def edificio(L0, L1, r, ed, n, q):
    p = q[0]; s = (int(r[:7]) if r[:7].isdigit() else sum(map(ord, r))) % 997; z0 = float(np.median(e.alt(p))); v = e.VISTO.get(r); G = e.GAMA_ALTA if n > 4 else e.GAMA; h = e.h
    w, w2, w3, est = (h(v[0]), h(v[1]), h(v[2]), v[3]) if v else (G[s % 10], G[(s*7) % 10], G[(s*3) % 10], 3 if e.nave(ed, n, p) else int(s % 5 == 0 and n > 3)); w, w2, w3 = map(LIN, (w, w2, w3) if v else [np.asarray(c)*.62+np.mean(c)*.38*np.array((1.04, 1., .93)) for c in (w, w2, w3)])
    H_ = e.alto(r, n, p.mean(0), est); z1 = z0+H_; t, teja, c, D, mid, W, pen = tejado(r, p, n, H_); za = lambda x: z1+pen*(W/2-np.abs((x-c)@D-mid)); E_ = np.array([-D[1], D[0]]); T = [np.array([p[a] for a in x]) for x in e.orejas(p)]; t = LIN(t, 1.35)*(np.array((1., .88, .74)) if teja else 1.)
    L0.cx = L1.cx = (z0, H_, .15+.5*((s*17) % 100)/100)            # vejez: unos edificios mas sucios que otros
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
            fondo = float(min(e.alt(P), e.alt(Q), e.alt((P+Q)/2)))-1.; zb = min(z0-4, fondo); col_ = fondo < z0-3.6      # en ladera el muro baja hasta el suelo (las casas del castillo quedaban en el aire); si cae mas de 2,6 m, sin puertas ni tiendas
            patio = libre and (col_ or PATIO[tuple(np.clip(e.px((P+Q)/2+f, .5), 0, (2*e.LX-1, 2*e.LY-1))[::-1])])      # patio interior: no se ve desde la calle
            if patio and est in (0, 1) and n > 1: a_ = lambda u, z: np.array([*(P+d*u), z]); k = max(1, round(l/3.1)); L0.quad(LE, [a_(0, z0), a_(l, z0), a_(l, z1), a_(0, z1)], [(0, n), (k, n), (k, 0), (0, 0)], w); liso(L0, EN, P, d, 0, l, zb, z0, w3)
            elif libre: fachada(L0, P, Q, z0, n, H_, s, est, w, w2, w3, tiendas.tramo(P, Q)); tiendas.pon(L0, L1, Muro(L0, P, Q), z0, n, H_, RO, EN)
            else: liso(L0, EN, P, d, 0, l, zb, z1, ciego)
            if libre and est in (0, 1) and n > 1: a_ = lambda u, z: np.array([*(P+d*u), z]); k = max(1, round(l/3.1)); L1.quad(LE, [a_(0, z0), a_(l, z0), a_(l, z1), a_(0, z1)], [(0, n), (k, n), (k, 0), (0, 0)], w); liso(L1, EN, P, d, 0, l, zb, z0, w3)
            else: liso(L1, PI if est == 2 and libre else EN, P, d, 0, l, zb, z1, col)
            pts = [P]+medio+[Q]                                      # hastial: lo que sube hasta el tejado
            for A, B in zip(pts, pts[1:]):
                hA, hB = float(za(A)), float(za(B)); m = PI if est == 2 and libre else EN; g = np.hypot(*(B-A))/3
                for M in (L0, L1):
                    if max(hA, hB) > z1+.02: M.quad(m, [[*A, z1], [*B, z1], [*B, hB], [*A, hA]], [(0, 0), (g, 0), (g, -(hB-z1)/3), (0, -(hA-z1)/3)], col)
                if libre and teja and est != 3 and l > 1.4: alero(L0, A, B, hA, hB, t)
_l, _n = e.nd.label(~e.EDI); _v = np.zeros(_n+1, bool)
for _c in e.VIAS:
    if _c["hw"] not in ("track", "service"): _i = np.clip(e.px(_c["q"], .5), 0, (2*e.LX-1, 2*e.LY-1)); _v[np.unique(_l[_i[:, 1], _i[:, 0]])] = True
PATIO = ~_v[_l] & ~e.EDI
def grupos(x, y, R):
    E, G, C = {}, {}, np.array([x, y])
    for r, ed, n, q in e.B:
        if r not in (e.TOROS, propios.COMARCAL) and not monumentos.es_torre(q[0].mean(0)): E.setdefault(r, []).append((r, ed, n, q))          # un edificio nunca se reparte entre dos modelos
    for r, L in E.items():
        c = np.vstack([q[0] for *_, q in L]).mean(0)
        if (e.rad(c) if x == y == 0 else np.hypot(*(c-C))) < R: G.setdefault("alc_"+r[:5].lower(), []).append((c, L))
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
    M = e.Malla(); f(M); T, N, U, K, C, *_ = M.junta(); A = T[..., :2].reshape(-1, 2); o = origen(A); L = Pieza(o); q = {1: PI, 2: TE, 7: RO}
    for t, u, k, c in zip(T, U, K, C):
        n = np.cross(t[1]-t[0], t[2]-t[0]); m = q.get(int(k), EN)
        if np.linalg.norm(n) < 1e-6: continue
        if m == RO: L.tri(m, t, u, c); continue
        if abs(n[2]) > .5*np.linalg.norm(n): uv = t[:, :2]/2.
        else: d = np.array([-n[1], n[0]])/np.hypot(n[0], n[1]); uv = np.stack([t[:, :2]@d/3., -t[:, 2]/3.], 1)
        L.tri(m, t, uv, LIN(c, 1.6))
    vis = set()
    for t in T[np.asarray(K) != propios.VEN]:                          # choque: las caras de pie que llegan al suelo
        n = np.cross(t[1]-t[0], t[2]-t[0]); g = np.linalg.norm(n)
        if g < 1e-6 or abs(n[2]) > .4*g or t[:, 2].min() > e.alt(t[:, :2]).min()+2.5: continue
        d = np.array([-n[1], n[0]])/np.hypot(n[0], n[1]); u = t[:, :2]@d; c = t[:, :2].mean(0); c = c+d*((u.max()+u.min())/2-c@d); l = u.max()-u.min(); k = (*np.round(c*2).astype(int), round(l*2))
        if l > .4 and k not in vis: vis.add(k); z0, z1 = t[:, 2].min()-1, max(t[:, 2].max(), t[:, 2].min()+1.); L.c.append([*map(float, c), float(z0+z1)/2, *map(float, d), float(l), float(z1-z0), .4])
    return empaqueta(nom, A, L, L, 1)
def _ini(*a): global _G; _G = grupos(*a)
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    a = tuple(map(float, sys.argv[1:4])); _ini(*a); K = sorted(_G, key=lambda k: -len(_G[k]))
    with ProcessPoolExecutor(int(os.environ.get("BA11_PROCESOS", 8)), initializer=_ini, initargs=a) as p: R = list(p.map(manzana, [(k,) for k in K], chunksize=4))
    R += [hito(n, f) for n, f, c in (("alc_toros", e.toros, e.TO), ("alc_iglesia", e.iglesia, e.SM_), ("alc_hospital", propios.nuevo, e.ll(41.05898, -.13164)), ("alc_comarcal", propios.comarcal, (225, -563)), ("alc_estacion", propios.estacion, propios.EC), ("alc_plaza", portadas.plaza, (0, 32)), ("alc_castillo", portadas.castillo, (-12, -205)), ("alc_corcho", monumentos.torreones, (-272, 27)), ("alc_fuente72", monumentos.fuente72, monumentos.FU), *((n, f, monumentos.ESTATUAS[n]) for n, f in (("alc_tambori", monumentos.tambori), ("alc_mujer", monumentos.mujer), ("alc_canto", monumentos.canto))), *((n, gasolineras.hacer(n), g["techos"][0][:2]) for n, g in gasolineras.G.items())) if (e.rad(np.array(c)) if a[0] == a[1] == 0 else np.hypot(*(np.array(c)-np.array(a[:2])))) < a[2]]
    out, col = zip(*R); tt = np.sum([c["tri"] for c in col], 0); assert len({c["t"] for c in col}) == len(col) and max(len(c["t"]) for c in col) <= 12, "nombres"
    mal = [(c["t"], round(c["r"])) for c in col if c["r"] > 260 and c["edificios"] > 1]; assert not mal, f"modelos demasiado grandes: {mal}"
    json.dump({c["t"]: c.pop("c") for c in col}, open("salida/replica/cajas.json", "w"))
    n = len({r for L in _G.values() for r, *_ in L}); assert sum(len({x[0] for x in L}) for L in _G.values()) == n, "un edificio esta en dos modelos"
    open("salida/replica/modelos.bin", "wb").write(struct.pack("<i", len(MAT))+b"".join(struct.pack("<i", len(x))+x.encode() for x in MAT)+struct.pack("<i", len(out))+b"".join(out)); json.dump(col, open("salida/replica/colocacion.json", "w"), indent=0)
    print(len(out), "modelos,", sum(c["edificios"] for c in col), "edificios; triangulos cerca y lejos:", tt.tolist(), "; el mayor:", max(c["tri"][0] for c in col), "; radio maximo", round(max(c["r"] for c in col)), "; MB", round(sum(map(len, out))/1e6))
