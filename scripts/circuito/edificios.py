"""Edificios, gradas, muros, vallas, puente de meta y rotulos de MotorLand, su choque, arboles, coches y servicios. -> salida/circuito/modelos.bin, colocacion.json, choque...
Plantas y sitios: OpenStreetMap (ODbL). Altos, colores y reparto de huecos, estimados mirando fotos. Rotulos en letra propia, sin copiar el logotipo. Uso: python scripts/circuito/edificios.py"""
import json, os, struct, sys
import numpy as np
sys.path[:0] = ["scripts/circuito", "scripts/replica"]; import base as b, geometria as GE
import escena as e, fabrica as FA, propios, tiendas, choque as CH
from gasolineras import cartel
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
Z, D = np.load(f"{b.SAL}/alturas.npy"), np.load(f"{b.SAL}/distancia.npy")
def _en(M, p): p = np.asarray(p, float); i = (p-b.X0)/4; return map_coordinates(M, [i[..., 1].ravel(), i[..., 0].ravel()], order=1, mode="nearest").reshape(p.shape[:-1])
e.alt = lambda p: _en(Z, p); alt = lambda p: float(_en(Z, p)); VEN = propios.VEN; h = e.h
BLANCO, GRIS, HORM, NEGRO, ROJO, VIDRIO = h("E9E8E4"), h("8D9194"), h("A8A59D"), h("1C1E21"), h("C4161C"), (.20, .27, .32)
T = b.T; PI = b.PISTA; tp = cKDTree(PI)
def ccw(P): return P if P[:, 0]@np.roll(P[:, 1], -1)-P[:, 1]@np.roll(P[:, 0], -1) > 0 else P[::-1]
def bloque(M, P, alto, col, planta=3.6, paso=3.2, ancho=2.2, hueco=1.5, techo=(.40, .395, .38), vuelo=0.):
    P = ccw(np.asarray(P, float)); z = float(np.median(_en(Z, P))); zt = z+alto; n = max(1, round(alto/planta))
    for a, c in zip(P, np.roll(P, -1, 0)):
        if np.hypot(*(c-a)) < .2: continue
        M.pared(a, c, z-2, zt, 3, col)
        if np.hypot(*(c-a)) > 4: propios.ventanas(M, a, c, z, zt, alto/n, paso, ancho, hueco, VIDRIO)
    c = P.mean(0); R = c+(P-c)*(1+vuelo); M.tri([[*R[i], zt] for t in e.orejas(R) for i in t], 3, techo); return z, zt
def boxes(M, P):
    """Edificio de boxes: portones a la calle de boxes, palcos acristalados encima y marquesina."""
    P = ccw(P); z = float(np.median(_en(Z, P))); zt = z+11.5; u = np.linalg.svd(P-P.mean(0))[2][0]; c = P.mean(0); v = np.array([-u[1], u[0]]); q = PI[np.hypot(*(PI-c).T).argmin()]; v = v if (q-c)@v > 0 else -v
    for a, d in zip(P, np.roll(P, -1, 0)):
        l = np.hypot(*(d-a))
        if l < .2: continue
        M.pared(a, d, z-2, zt, 3, BLANCO); f = np.array([(d-a)[1], -(d-a)[0]])/l
        if l < 4: continue
        if f@v > .8: propios.ventanas(M, a, d, z, z+4.6, 9., 6., 4.9, 3.7, (.33, .35, .38), base=.05); propios.ventanas(M, a, d, z+4.8, zt-.5, 3.4, 3., 2.7, 2.4, VIDRIO, base=.5)
        else: propios.ventanas(M, a, d, z, zt, 3.8, 3.4, 2.2, 1.6, VIDRIO)
    M.tri([[*P[i], zt] for t in e.orejas(P) for i in t], 3, (.40, .385, .345)); s = (P-c)@u; w = (P-c)@v; fr = w.max(); L = np.ptp(s); m = c+u*(s.max()+s.min())/2
    for k in range(int(L//30)+1): x = m+u*(-L/2+(k+.5)*L/(int(L//30)+1)); M.caja(x+v*(fr+1.2), *u, L/(int(L//30)+1)-.3, 3.2, zt-.35, zt+.1, 3, (.30, .32, .35))      # marquesina
    for sg, y in ((1, fr+2.9), (-1, w.min()-.12)):
        x = m+v*(y if sg > 0 else y); d = u if np.array([u[1], -u[0]])@(v*sg) > 0 else -u; M.caja(x-v*sg*.1, *u, 25, .12, zt+.1, zt+3.0, 3, NEGRO); cartel(M, x, d, zt+.15, 22.4, 2.8, tiendas.cual("MotorLand Aragón"))
def grada(M, P):
    """Graderio por filas entre la linea de delante (la que da a la pista) y la de atras."""
    P = ccw(P[:-1]); n = len(P)
    if n % 2: P = np.delete(P, np.hypot(*(np.roll(P, -1, 0)-P).T).argmin(), 0); n -= 1
    c = [(np.roll(P, -r, 0)[:n//2], np.roll(P, -r, 0)[n//2:][::-1]) for r in range(n)]; A, B = min(c, key=lambda x: np.hypot(*(x[0]-x[1]).T).sum()+(1e6 if np.hypot(*np.diff(x[0], axis=0).T).sum() < np.hypot(*(x[0][0]-x[1][0])) else 0))
    if tp.query(A)[0].mean() > tp.query(B)[0].mean(): A, B = B, A
    N = max(6, round(float(np.hypot(*(A-B).T).mean())/.85)); H = .45
    for a0, a1, b0, b1 in zip(A, A[1:], B, B[1:]):
        k = max(1, round(np.hypot(*(a1-a0))/20))
        for j in range(k):
            f = lambda x, y, t: x+(y-x)*t; p0, p1, q0, q1 = f(a0, a1, j/k), f(a0, a1, (j+1)/k), f(b0, b1, j/k), f(b0, b1, (j+1)/k); z = max(alt(p0), alt(p1))+.9; s0 = z-2.5
            fl = np.cross(p1-p0, q0-p0) < 0; t4 = lambda a, b_, c, d, col: M.tri([a, c, b_, a, d, c] if fl else [a, b_, c, a, c, d], 3, col)
            suelo = [max(alt(f(f(p0, p1, x), f(q0, q1, x), (r+y)/N)) for x in (0., .25, .5, .75, 1.) for y in (0., .5, 1.)) for r in range(N)]; Hs = np.maximum(z+np.arange(N)*H, np.array(suelo)+.3); Hs = np.maximum.accumulate(Hs)      # en ladera, cada fila queda por encima de la tierra
            for r in range(N):
                x0, x1, y0, y1 = f(p0, q0, r/N), f(p1, q1, r/N), f(p0, q0, (r+1)/N), f(p1, q1, (r+1)/N); zz = Hs[r]; an = Hs[r-1] if r else s0
                t4([*x0, an], [*x1, an], [*x1, zz], [*x0, zz], (.60, .60, .58)); t4([*x0, zz], [*x1, zz], [*y1, zz], [*y0, zz], (.70, .70, .68) if r % 2 else (.55, .57, .60))
                t4([*y0, s0], [*x0, s0], [*x0, zz], [*y0, zz], HORM)
                t4([*x1, s0], [*y1, s0], [*y1, zz], [*x1, zz], HORM)
            zt = Hs[-1]+H+1.; t4([*q1, s0], [*q0, s0], [*q0, zt], [*q1, zt], HORM); t4([*q0, Hs[-1]], [*q1, Hs[-1]], [*q1, zt], [*q0, zt], HORM)
def puente(M):
    a, c = (GE.foto(*p)+T for p in GE.PUENTE); d = (c-a)/np.hypot(*(c-a)); a, c = a-d*4, c+d*4; z = max(alt(a), alt(c), alt((a+c)/2)); l = float(np.hypot(*(c-a))); m = (a+c)/2; n = np.array([-d[1], d[0]])
    M.caja(m, *d, l, 2.6, z+6.4, z+6.7, 3, GRIS); M.caja(m, *d, l, 2.4, z+6.7, z+9., 3, NEGRO); [M.caja(q, *d, 1.2, 2.4, alt(q)-1, z+6.4, 3, HORM) for q in (a+d*.6, c-d*.6)]
    for s in (1, -1): cartel(M, m-n*s*1.26, d*s, z+6.85, 15.2, 1.9, tiendas.cual("MotorLand Aragón"))
    for x in np.linspace(-3, 3, 5): M.caja(m+d*x-n*1.4, *d, .5, .2, z+5.5, z+6.4, 3, NEGRO); M.caja(m+d*x-n*1.52, *d, .3, .06, z+5.6, z+6.3, VEN, (.45, .03, .03))      # semaforo de salida
def pasarelas(M):
    P = [(t, q) for _, t, q in b.W if t.get("bridge")]; W = [q for t, q in P if t["highway"] != "steps"]; zt = [max(alt(x) for x in q)+5.6 for q in W]
    for q, z in zip(W, zt):
        d = (q[-1]-q[0])/np.hypot(*(q[-1]-q[0])); l = float(np.hypot(*(q[-1]-q[0]))); M.caja((q[0]+q[-1])/2, *d, l, 2.4, z-.4, z, 3, GRIS); n = np.array([-d[1], d[0]])
        for s in (1, -1): M.caja((q[0]+q[-1])/2+n*s*1.17, *d, l, .06, z, z+1.1, 3, ROJO)
        for x in (q[0], q[-1]): M.caja(x, *d, .5, 1.6, alt(x)-1, z-.4, 3, HORM)
    for t, q in P:
        if t["highway"] != "steps": continue
        i = min(range(len(W)), key=lambda i: min(np.hypot(*(a-c)) for a in (q[0], q[-1]) for c in (W[i][0], W[i][-1]))); q = q if min(np.hypot(*(q[0]-c)) for c in (W[i][0], W[i][-1])) < min(np.hypot(*(q[-1]-c)) for c in (W[i][0], W[i][-1])) else q[::-1]
        r = b.remuestra(q, .6); z1 = alt(q[-1])
        for k, (x, y) in enumerate(zip(r, r[1:])): d = (y-x)/np.hypot(*(y-x)); g = zt[i]+(z1+.1-zt[i])*(k+1)/len(r); M.caja((x+y)/2, *d, .62, 1.8, g-.35, g, 3, GRIS)
def presa(M):
    """Presa de La Estanca: muro de hormigon con pretil a los dos lados. Alto sobre el agua estimado."""
    P = b.remuestra(b.PRESA, 8.)
    for p, q in zip(P, P[1:]):
        d = (q-p)/np.hypot(*(q-p)); n = np.array([-d[1], d[0]]); l = float(np.hypot(*(q-p)))+.02; m = (p+q)/2; zt = b.AGUA+1.6; M.caja(m, *d, l, 5., min(alt(p), alt(q), b.AGUA)-4, zt, 3, HORM)
        for s in (1, -1): M.caja(m+n*s*2.4, *d, l, .2, zt, zt+1., 3, GRIS)
def tamborilero(M):
    """Monumento al tambor, en la orilla de La Estanca: tamborilero de piedra con tunica y tercerol sobre un pedestal blanco. Medidas a ojo, comparando con la gente que sale a su lado en la prensa."""
    c = np.array([-5257., 949.])+T; z = float(alt(c)); an = np.linspace(0, 2*np.pi, 13); PIED, CARA = (.56, .51, .43), (.64, .59, .50); d = lambda e, n: c+np.array([e, n])
    def tubo(o, niv, col, sx=1., sy=.8):      # cuerpo torneado: (radio, alto) de abajo arriba
        R = [(o+r*np.c_[sx*np.cos(an), sy*np.sin(an)], h) for r, h in niv]
        for (a, h0), (q, h1) in zip(R, R[1:]): [M.tri([[*a[i], h0], [*a[i+1], h0], [*q[i+1], h1], [*a[i], h0], [*q[i+1], h1], [*q[i], h1]], 3, col) for i in range(12)]
        a, h = R[-1]; [M.tri([[*o, h], [*a[i], h], [*a[i+1], h]], 3, col) for i in range(12)]
    M.caja(c, 1, 0, 3.4, 3.4, z-1., z+.25, 3, HORM); M.caja(c, 1, 0, 1.5, 1.5, z+.25, z+2.2, 3, BLANCO); M.caja(c, 1, 0, 2., 1.9, z+2.2, z+3., 3, BLANCO); M.caja(c, 1, 0, 1.6, 1.5, z+3., z+3.3, 3, BLANCO); z += 3.3
    tubo(c, [(.72, z), (.62, z+.5), (.50, z+1.6), (.44, z+1.9), (.56, z+2.5), (.52, z+2.75), (.17, z+2.9)], PIED); tubo(c, [(.15, z+2.85), (.21, z+3.05), (.21, z+3.25), (.13, z+3.38)], CARA, 1., 1.)
    tubo(c, [(.25, z+3.22), (.24, z+3.36), (.05, z+3.62)], PIED, 1., 1.); M.caja(d(0, .2), 1, 0, .5, .16, z+2.3, z+3.25, 3, PIED)          # tercerol: capucha y caida por la espalda
    tubo(d(.12, -.72), [(.42, z+1.55), (.42, z+2.)], PIED, 1., 1.); [tubo(d(.12, -.72), [(.45, z+h), (.45, z+h+.07)], CARA, 1., 1.) for h in (1.53, 1.95)]
    [M.caja(d(s*.52, -.3), 0, 1, .75, .17, z+2.05, z+2.28, 3, PIED) for s in (1, -1)]
def mastil(p, alto, g): return lambda M: (M.caja(p, 1, 0, g*2.2, g*2.2, alt(p)-1, alt(p)+.8, 3, HORM), [M.caja(p, 1, 0, g*(1-.6*i/6), g*(1-.6*i/6), alt(p)+alto*i/6, alt(p)+alto*(i+1)/6, 3, ROJO if i % 2 else BLANCO) for i in range(6)])
def totem(p, hacia, n, w=10.):
    def f(M): q = np.array(p)+T; d = np.array(hacia, float); d /= np.hypot(*d); d = np.array([-d[1], d[0]]); z = alt(q); M.caja(q, *d, w+1, .6, z-.8, z+w/8+1.1, 3, NEGRO); [cartel(M, q+np.array([d[1], -d[0]])*s*.33, d*s, z+.7, w, w/8, n) for s in (1, -1)]
    return f
def boxes_muro():
    """Muro entre la recta y la calle de boxes: a mitad de la franja que las separa."""
    q = next(q for n, q, _ in b.OTRAS if "Pit" in n); d, k = tp.query(q); ok = (d > 13.6) & (d < 32); i = np.flatnonzero(ok); g = np.split(i, np.flatnonzero(np.diff(i) > 1)+1); i = max(g, key=len)[3:-3]; u = (PI[k[i]]-q[i])/d[i][:, None]; w = b.J["ancho"]/2; return q[i]+u*((5.+d[i]-w)/2)[:, None]
def lineas(M, cel):
    """Muros y guardarrailes del trozo de 128 m: postes cada 4 m y banda inclinada con el terreno."""
    for k, p, q in cel:
        d = (q-p)/max(np.hypot(*(q-p)), 1e-6); n = np.array([d[1], -d[0]]); zp, zq = alt(p), alt(q); g = .16 if k else .05
        for z0, z1, col in (((-.8, 1.05, (.80, .80, .78)),) if k else ((.38, .74, (.62, .64, .66)), (.78, .98, (.62, .64, .66)))):
            for s in (1, -1): a, c = (p, q) if s > 0 else (q, p); za, zc = (zp, zq) if s > 0 else (zq, zp); o = n*s*g; M.tri([[*(a+o), za+z0], [*(c+o), zc+z0], [*(c+o), zc+z1], [*(a+o), za+z0], [*(c+o), zc+z1], [*(a+o), za+z1]], 3, col)
            if k: a, c = n*g, -n*g; M.tri([[*(p+a), zp+z1], [*(q+a), zq+z1], [*(q+c), zq+z1], [*(p+a), zp+z1], [*(q+c), zq+z1], [*(p+c), zp+z1]], 3, col)
        if not k: M.caja(p, *d, .12, .12, zp-.5, zp+2.6, 3, GRIS); [M.tri([[*(p+n*s*.02), zp+y], [*(q+n*s*.02), zq+y], [*(q+n*s*.02), zq+y+.03], [*(p+n*s*.02), zp+y], [*(q+n*s*.02), zq+y+.03], [*(p+n*s*.02), zp+y+.03]] if s > 0 else [[*(q+n*s*.02), zq+y], [*(p+n*s*.02), zp+y], [*(p+n*s*.02), zp+y+.03], [*(q+n*s*.02), zq+y], [*(p+n*s*.02), zp+y+.03], [*(q+n*s*.02), zq+y+.03]], 3, GRIS) for y in (1.5, 2.05, 2.55) for s in (1, -1)]
# --- servicios: explanadas del paddock. Empresa con nombre ficticio del juego
PUNTOS = [("paddock", "tradeaux", [("CompanyPoint", -5700, 3115, -38), ("UnloadEasy", -5672, 3112, 142), ("UnloadMedium", -5690, 3092, 52), ("UnloadHard", -5678, 3083, 52), ("Trailer", -5712, 3130, -38), ("Trailer", -5706, 3138, -38)]),
          ("dormir", None, [("Parking", -5588, 2985, -38), ("Parking", -5572, 2973, -38)])]
def main():
    R = []; cerca = lambda P: float(_en(D, np.mean(P, 0))) < 12; mas = lambda n, f: R.append(FA.hito(n, f)); nb = 0; via = cKDTree(np.vstack([PI, *[q for _, q, _ in b.OTRAS], *[q for _, q, _, _ in b.VIALES]])); med = np.concatenate([np.full(len(PI), b.J["ancho"]/2), *[np.full(len(q), w) for _, q, w in b.OTRAS], *[np.full(len(q), w) for _, q, w, _ in b.VIALES]])
    ROT = {230261827: "MOTORLAND ARAGÓN", 862816583: "CENTRO MÉDICO", 862878997: "CIUDAD DEL MOTOR DE ARAGÓN", 863006858: "CONTROL DE CARRERA" if False else None, 1060445418: "LA PERCA", 232367077: "CAMPING"}
    for i, t, P in b.EDIF:
        if not cerca(P) or "abandoned:building" in t: continue
        nb += 1
        if i == 193752607: mas("mle_boxes", lambda M: boxes(M, P)); continue
        n = int(t.get("building:levels", 1)); alto = {230261827: 7.5, 862878997: 7.}.get(i, 1+3.3*n)
        def f(M):
            z, zt = bloque(M, P, alto, BLANCO if n > 1 or ROT.get(i) else HORM, paso=2.6 if i == 230261827 else 3.4, ancho=2.3 if i == 230261827 else 1.8, hueco=2. if i == 230261827 else 1.2, vuelo=.03)
            if ROT.get(i):                                            # rotulo en las dos paredes mas largas
                Q = ccw(P); l = np.hypot(*(np.roll(Q, -1, 0)-Q).T)
                for k in np.argsort(-l)[:2]: a, c = Q[k], np.roll(Q, -1, 0)[k]; d = (c-a)/l[k]; w = min(l[k]*.7, 14.); cartel(M, (a+c)/2+np.array([d[1], -d[0]])*.12, d, zt-w/8-.15, w, w/8, tiendas.cual(ROT[i]))
        mas(f"mle_{i % 10**7:07d}", f)
    for k, P in enumerate(b.GRADAS): mas(f"mlg_{k}", lambda M: grada(M, P))
    mas("mle_meta", puente); mas("mle_pasar", pasarelas)
    for t, p in b.NODOS:
        if t.get("man_made") in ("mast", "communications_tower") and _en(D, p) < 12: mas(f"mle_{'mastil' if t['man_made'] == 'mast' else 'torre'}", mastil(p, 18. if t["man_made"] == "mast" else 30., .7 if t["man_made"] == "mast" else 1.3))
    mas("mle_presa", presa); mas("mle_tambor", tamborilero)
    for k, x in enumerate(TOTEMS): mas(f"mlt_{k}", totem(*x[:2], tiendas.cual(x[2]), *x[3:]))
    C = {}; km = [0, 0]
    for k, q in [*[(0, q) for q in b.VALLAS], *[(1, q) for q in b.MUROS], (1, boxes_muro())]:
        r = b.remuestra(q, 4.)
        for p, s in zip(r, r[1:]):
            m = (p+s)/2; d, j = via.query([p, m, s], k=12)
            if _en(D, m) > 16 or (d < med[j]+.35).any(): continue     # puertas: donde cruza un vial o una pista no hay valla
            C.setdefault(tuple(((m-b.X0)//128).astype(int)), []).append((k, p, s)); km[k] += np.hypot(*(s-p))/1000
    for (i, j), c in sorted(C.items()): mas(f"mlv_{i:02d}{j:02d}", lambda M: lineas(M, c))
    print(nb, "edificios,", len(b.GRADAS), "gradas; km de valla y de muro:", [round(x, 2) for x in km])
    out, col = zip(*R); assert len({c["t"] for c in col}) == len(col) and max(len(c["t"]) for c in col) <= 12; cajas = [x for c in col for x in c.pop("c")]
    open(f"{b.SAL}/modelos.bin", "wb").write(struct.pack("<i", len(FA.MAT))+b"".join(struct.pack("<i", len(x))+x.encode() for x in FA.MAT)+struct.pack("<i", len(out))+b"".join(out)); json.dump(col, open(f"{b.SAL}/colocacion.json", "w"), indent=0); print(len(out), "modelos; triangulos", sum(c["tri"][0] for c in col), "; el mayor", max((c["tri"][0], c["t"]) for c in col), "; radio maximo", round(max(c["r"] for c in col)))
    # arboles sueltos de OpenStreetMap y los que se ven en la foto
    A = arboles(via, med); json.dump(dict(modelos=json.load(open("salida/replica/arboles.json"))["modelos"], arboles=A), open(f"{b.SAL}/arboles.json", "w"))
    for a in A: cajas.append([a[0], a[1], a[2]+2, 1., 0., .5, 6., .5])
    G, mal = {}, 0                                                    # choque, en cuadros de 64 m; nada dentro de la pista ni de un vial
    for c in cajas:
        t = np.linspace(-.5, .5, max(2, int(c[5])+1))[:, None]*c[5]*np.array(c[3:5])+c[:2]; d, j = via.query(t)
        if (d < med[j]-.2).any() and c[2]-c[6]/2 < alt(np.array(c[:2]))+3.5: mal += 1; continue
        G.setdefault(tuple(((np.array(c[:2])-b.X0)//64).astype(int)), []).append(c)
    dd = f"{b.SAL}/choque"; os.makedirs(dd, exist_ok=True); [os.remove(f"{dd}/{f}") for f in os.listdir(dd)]; S = []
    for (i, j), C in sorted(G.items()):
        o = *(b.X0+(np.array([i, j])+.5)*64), float(np.median([c[2] for c in C])); t = f"cm_{i:02d}{j:02d}"; S.append(dict(t=t, x=o[0], y=o[1], z=o[2], r=round(max(np.hypot(c[0]-o[0], c[1]-o[1])+c[5]/2 for c in C), 1))); open(f"{dd}/{t}.pmc", "wb").write(CH.pmc([((c[0]-o[0], c[1]-o[1], c[2]-o[2]), c[3], c[4], c[5], c[6], c[7]) for c in C]))
    json.dump(S, open(f"{b.SAL}/choque.json", "w")); print(len(S), "cuadros con", sum(map(len, G.values())), "cajas de choque; quitadas por pisar calzada:", mal, "; arboles:", len(A))
    # coches en las plazas pintadas
    az = np.random.default_rng(44600); O = []; SITIO = cKDTree([np.array(q[1:3], float)+T for _, _, L in PUNTOS for q in L])
    for P in b.PLAZAS:
        c = P[:-1].mean(0)
        if _en(D, c) > 8 or az.random() > .16 or via.query(c)[0] < 5 or SITIO.query(c)[0] < 16: continue      # ni donde paran los camiones
        l = np.diff(P, axis=0); k = np.hypot(*l.T).argmax(); d = l[k]/np.hypot(*l[k])*(1 if az.random() < .5 else -1)
        if np.hypot(*l[k]) < 3.5: continue
        g = np.array([_en(Z, c+np.array(x))-_en(Z, c-np.array(x)) for x in ((2, 0), (0, 2))])/4; u = np.array([-g[0], -g[1], 1.]); u /= np.linalg.norm(u); r = lambda v: [round(float(a), 4) for a in v]
        O.append(dict(c="M", t="1097" if az.random() < .6 else "1206", l="default", v="default", p=r([*c, alt(c)+.06]), f=r(d), u=r(u), r=4))
    json.dump(O, open(f"{b.SAL}/mobiliario.json", "w")); print(len(O), "coches aparcados"); json.dump([], open(f"{b.SAL}/gasolineras.json", "w")); servicios()
TOTEMS = [((-5926., 3556.), (1, .3), "MotorLand Aragón", 9.), ((-5910., 3581.), (1, 0), "MotorLand Aragón", 14.), ((-6711., 3099.), (1, .6), "MotorLand Aragón", 14.), ((-4895., 2474.), (1, .4), "MotorLand Aragón", 16.), ((-4156., 2246.), (1, .3), "LA ESTANCA", 12.), ((-4640., 1822.), (0, -1), "CAMPING", 7.)]
def arboles(via, med):
    """Copas oscuras y verdosas de la ortofoto (arbolado de las carreteras, el paddock y las rotondas)."""
    import suelo as S; from scipy import ndimage as nd
    O = S.orto(); R, V, A = O[..., 0], O[..., 1], O[..., 2]; m = (V > R+1) & (V > A+4) & (O.mean(2) < 105); F = np.load(f"{b.SAL}/campos.npy").astype(np.float32); m &= (F[:4].min(0) > 1.); m[:-1, :-1] &= np.kron(b.lago(np.dstack(np.meshgrid(np.arange(b.NX//4)*4.+2+b.X0[0], np.arange(b.NY//4)*4.+2+b.X0[1])).reshape(-1, 2)).reshape(b.NY//4, b.NX//4) > 3, np.ones((4, 4), bool)); m &= nd.zoom(D, 4, order=1)[:b.NY+1, :b.NX+1] < 18; m = nd.binary_opening(m, iterations=1); d = nd.distance_transform_edt(m); pk = (d == nd.maximum_filter(d, 7)) & (d > 1.2); P = b.X0+np.argwhere(pk)[:, ::-1]; r = d[pk]
    P = np.vstack([P, [p for t, p in b.NODOS if t.get("natural") == "tree" and _en(D, p) < 18]]); r = np.r_[r, np.full(len(P)-len(r), 2.2)]; q, j = via.query(P); ok = q > med[j]+2.; P, r = P[ok], r[ok]; az = np.random.default_rng(7)
    k, no, v4 = [], np.zeros(len(P), bool), cKDTree(P).query_ball_point(P, 4.)      # separados al menos 4 m
    for i in np.argsort(-r, kind="stable"):
        if not no[i]: k.append(i); no[v4[i]] = True
    return [[round(float(P[i][0]), 2), round(float(P[i][1]), 2), round(alt(P[i]), 2), round(float(min(r[i]+.6, 3.5)), 2), 1 if az.random() < .6 else 0, int(az.random()*360)] for i in k[:4500]]
def servicios():
    Q = json.load(open(f"{b.SAL}/red_ciudad.json", encoding="utf-8"))["piezas"]; o = []; C = {z["t"]: np.array(z["centro"][:2]) for z in Q if not z["rot"]}
    for n, emp, L in PUNTOS:
        c = np.mean([x[1:3] for x in L], 0)+T; t = min(C, key=lambda k: np.hypot(*(C[k]-c))); l = np.hypot(*(C.pop(t)-c)); H = [alt(np.array(x[1:3])+T) for x in L]; print(f"{n}: {t} a {l:.0f} m; desnivel {np.ptp(H):.1f} m")
        for (tipo, x, y, g), z in zip(L, H): a = np.radians(g); o.append(dict(servicio=n, empresa=emp, tipo=tipo, pieza=t, p=[x+float(T[0]), y+float(T[1]), round(z, 3)], d=[round(float(np.cos(a)), 5), round(float(np.sin(a)), 5)]))
    json.dump(o, open(f"{b.SAL}/servicios.json", "w"), indent=0)
if __name__ == "__main__": main()
