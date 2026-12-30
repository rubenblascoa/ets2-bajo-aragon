"""Fachadas con los materiales del juego (decision 031): marcos, cristal con interior, persianas, puertas viejas, toldos, bajantes, cables y suciedad.
Las texturas son las de SCS, citadas por su ruta: no se copia ninguna. Los recortes (u0, u1, v0, v1) estan medidos sobre ellas con ver_dds.py. Lo usa fabrica.py"""
import struct, numpy as np
from texturas import HUECOS
# nombre | capas de coordenadas, y t si el material lleva relieve (tangentes). El .mat de cada uno lo escribe texturas.py
MAT = ["muro|3t", "sillar|3", "tejado|3", "huecos|1", "baranda|1", "lejos|1", "marcos|1", "vidrio|2", "maderas|1t", "puertas|1", "persiana|1", "cables|1", "chapa|3t", "toldo|1", "clima|1t", "rotulo|1"]
EN, PI, TE, HU, BA, LE, MR, VI, MA, PU, PE, CB, CH, TO, CL, RO = range(16); CAPAS = [int(m.split("|")[1][0]) for m in MAT]
R_, PB, H = .16, 3.7, 3.05                                          # hondo de la ventana, planta baja y planta
NH = len(HUECOS); BLANCO = (.5, .985)                                # punto blanco de las laminas de sombras de SCS: no cambia el color
class Pieza:
    def __init__(s, o): s.o, s.q, s.c, s.cx = o, {}, [], (0., 1e9, 0.)  # c: cajas de choque (choque.py); cx: pie, alto y vejez del edificio, para la suciedad
    def quad(s, m, P, uv, c, t=(0, 1, 2, 0, 2, 3)):
        """Cuatro puntos (x este, y norte, z alto) en sentido contrario al reloj vistos desde fuera."""
        uv = np.asarray(uv, float); P = np.asarray(P, float)
        if m == EN: uv = np.stack([uv[:, 0]*.375, .262+(uv[:, 1]-uv[:, 1].min())*.1875], 1)      # el enlucido de SCS mide 8 x 16 m y tiene molduras en .25 y .75
        s.q.setdefault(m, []).append((P, uv, c, t, s.cx))
    def tri(s, m, P, uv, c): s.quad(m, P, uv, c, (0, 1, 2))
    def bytes(s):
        o, n = b"", 0
        for m, L in s.q.items():
            K = CAPAS[m]; luz = 1.8 if m in (EN, CH) else 1.5 if m == PI else 1.       # enlucido y chapa de SCS con su suciedad: 0,28 en lineal, frente a 0,72 de las lisas (visto en el juego)
            for i in range(0, len(L), 16000):
                T = L[i:i+16000]; n_ = np.array([len(t[0]) for t in T]); Z = np.concatenate([t[0] for t in T]); P = Z-s.o; P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1); k = np.r_[0, np.cumsum(n_)[:-1]]      # al juego: x este, y arriba, z sur
                v = np.cross(Z[k+1]-Z[k], Z[k+2]-Z[k]); v /= np.linalg.norm(v, axis=1, keepdims=True)+1e-12; N = np.repeat(np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1), n_, 0); m_ = np.array([len(t[3]) for t in T]); I = np.concatenate([t[3] for t in T])+np.repeat(k, m_)
                UV = np.concatenate([t[1] for t in T]); C = np.full((len(Z), 4), 255.); C[:, :3] = np.repeat(np.clip(np.array([t[2] for t in T], float)*128*luz, 0, 255), n_, 0)
                if K == 3:                                          # sombras (sin usar) y suciedad: churretes arriba y humedad abajo; el alfa del vertice dice cuanta
                    cx = np.repeat(np.array([t[4] for t in T], float), n_, 0); r = np.clip((Z[:, 2]-cx[:, 0])/cx[:, 1], 0, 1); C[:, 3] = 255*(1-cx[:, 2])
                    d = (Z[:, 0]*.62+Z[:, 1]*.78)/9. if m == TE else UV[:, 0]*(8/9. if m != PI else .4); UV = np.hstack([UV, np.tile(BLANCO, (len(UV), 1)), np.stack([d, .30+(Z[:, 1]/40 % .05) if m == TE else .425+.178*(1-r)], 1)])
                if K == 2: UV = np.hstack([UV, np.tile((.97, .88), (len(UV), 1))])
                o += struct.pack("<3i", m, len(P), len(I)//3)+np.hstack([P, N, UV]).astype("<f4").tobytes()+C.astype(np.uint8).tobytes()+np.array(I, "<u2").tobytes(); n += 1
        return struct.pack("<i", n)+o, sum(len(t[3])//3 for L in s.q.values() for t in L)
GAN = 1.                                                             # claridad de todo lo que lleva tres capas; se ajusta mirando el juego
LIN = lambda c, g=1.9: np.asarray(c, float)**g/.72                   # el juego multiplica en luz lineal; las texturas lisas tienen 0,86 de media (0,72 en lineal)
az = lambda i, t, s: (lambda x: x-np.floor(x))(np.sin(i*12.9898+t*78.233+s*37.719)*43758.5453)
uvr = lambda r, esp=False: [(r[1], r[3]), (r[0], r[3]), (r[0], r[2]), (r[1], r[2])] if esp else [(r[0], r[3]), (r[1], r[3]), (r[1], r[2]), (r[0], r[2])]
# --- recortes de las laminas de SCS
VENTANA = [(.303, .640, .253, .372), (.303, .640, .253, .372), (.002, .143, .127, .249), (.815, .990, .253, .372)]                  # la primera, corredera de aluminio, es la mas comun
BALCONERA = (.565, .672, .379, .498); TIENDA = [(.156, .545, .127, .249), (.556, .998, .127, .249), (.003, .293, .252, .373)]
PUERTA = [(.002, .100, .002, .246), (.109, .217, .002, .246), (.220, .322, .002, .246), (.329, .425, .002, .246), (.432, .520, .002, .246), (.646, .751, .002, .246), (.757, .870, .002, .246), (.490, .592, .257, .496), (.594, .696, .257, .496)]
PORTON = [(.002, .164, .262, .545), (.168, .318, .262, .545), (.321, .487, .262, .545)]; TABLAS = [(.128, .249, .551, .770), (.252, .380, .551, .770), (.406, .558, .776, .996), (.717, .835, .776, .996)]
POSTIGO = [(.002, .122, .552, .770), (.381, .488, .553, .770), (.002, .140, .777, .996), (.142, .273, .777, .996), (.276, .404, .777, .996), (.560, .715, .777, .996)]
ENROLLABLE = [(.002, .318, .002, .205), (.322, .498, .002, .205), (.210, .496, .378, .580), (.002, .202, .378, .580)]; NAVE = [(.210, .496, .378, .580), (.182, .338, .588, .872), (.342, .498, .588, .872), (.002, .318, .002, .205)]
CORTINA = [(.092, .155), (.157, .218), (.222, .262), (.264, .315), (.320, .440), (.445, .548)]; BARANDA = [(.002, .122), (.127, .247), (.500, .618), (.627, .735), (.258, .360)]; TOLDO = [(.002, .162), (.168, .328), (.335, .493), (.503, .662)]
MARCO = [(.98, .98, .96), (.98, .98, .96), (.20, .12, .07), (.33, .20, .11), (.42, .43, .44), (.10, .17, .13)]                        # blanco, madera, nogal, aluminio y verde
ROTULO = [(.10, .16, .30), (.36, .07, .06), (.07, .20, .12), (.10, .10, .11), (.55, .40, .12), (.62, .60, .55)]
class Muro:
    """Una pared vista desde la calle: P y Q son sus esquinas, d la direccion y f hacia fuera."""
    def __init__(s, M, P, Q): s.M, s.P, s.l = M, P, np.hypot(*(Q-P)); s.d = (Q-P)/s.l; s.f = np.array([s.d[1], -s.d[0]])
    def a(s, u, z, h=0.): return np.array([*(s.P+s.d*u+s.f*h), z])
    def lam(s, m, u0, u1, z0, z1, h, uv, c): s.M.quad(m, [s.a(u0, z0, h), s.a(u1, z0, h), s.a(u1, z1, h), s.a(u0, z1, h)], uv, c)
    def liso(s, m, u0, u1, z0, z1, c, k=3., h=0.):
        if u1-u0 < .01 or z1-z0 < .01: return
        g = 7.6 if m == EN else 3.9 if m == CH else 1e9              # sin pisar las molduras de la lamina
        t = int(np.ceil((z1-z0)/g))
        if t > 1:
            for q in range(t): s.liso(m, u0, u1, z0+(z1-z0)*q/t, z0+(z1-z0)*(q+1)/t, c, k, h)
            return
        uv = [(u0/8, .262+(z1-z0)/16), (u1/8, .262+(z1-z0)/16), (u1/8, .262), (u0/8, .262)] if m == CH else [(u0/k, -z0/k), (u1/k, -z0/k), (u1/k, -z1/k), (u0/k, -z1/k)]; s.lam(m, u0, u1, z0, z1, h, uv, c)
    def caja(s, m, u0, u1, z0, z1, h0, h1, uv, c, m2=EN, c2=None, tapa=True):
        """Bulto pegado a la pared: frente, costados y, si se ven, tapa y fondo."""
        c2 = c if c2 is None else c2; q = [(0, 0), (.1, 0), (.1, .2), (0, .2)]; a = s.a; s.lam(m, u0, u1, z0, z1, h1, uv, c)
        s.M.quad(m2, [a(u0, z0, h0), a(u0, z0, h1), a(u0, z1, h1), a(u0, z1, h0)], q, c2); s.M.quad(m2, [a(u1, z0, h1), a(u1, z0, h0), a(u1, z1, h0), a(u1, z1, h1)], q, c2)
        if tapa: s.M.quad(m2, [a(u0, z1, h1), a(u1, z1, h1), a(u1, z1, h0), a(u0, z1, h0)], q, c2); s.M.quad(m2, [a(u0, z0, h0), a(u1, z0, h0), a(u1, z0, h1), a(u0, z0, h1)], q, np.asarray(c2)*.7)
    def jambas(s, u0, u1, z0, z1, w, alf):
        a = s.a; q = [(0, 0), (.05, 0), (.05, 1), (0, 1)]; w2 = np.asarray(w)*.85
        s.M.quad(EN, [a(u0, z0), a(u0, z0, -R_), a(u0, z1, -R_), a(u0, z1)], q, w2); s.M.quad(EN, [a(u1, z0, -R_), a(u1, z0), a(u1, z1), a(u1, z1, -R_)], q, w2); s.M.quad(EN, [a(u0, z1, -R_), a(u1, z1, -R_), a(u1, z1), a(u0, z1)], q, w2*.8)
        if alf: s.caja(EN, u0-.06, u1+.06, z0-.05, z0+.01, -R_, .05, q, (1.05, 1., .92))
    def cristal(s, u0, u1, z0, z1, r, tienda=False):
        """Se ve la habitacion (o la cortina) que trae el juego; de noche se enciende sola."""
        g, k = u1-u0, z1-z0
        if tienda: v0 = .252 if r < .4 else .377 if r < .75 else .752; u = r*7 % .85; q = (u, u+min(.14, g*.045), v0+.012, v0+.121)
        elif r < .55: i = CORTINA[int(r/.55*len(CORTINA))]; q = (*i, .884, .884+min(.105, k*.05))
        else: u = r*13 % .92; v = (.004, .129, .629)[int(r*31) % 3]; q = (u, u+g*.042, v+.02, v+.02+min(.095, k*.042))
        s.lam(VI, u0, u1, z0, z1, -R_, uvr(q), (1, 1, 1))
def ventana(W, c, g, z0, z1, k, i, p, w, postigos, bal, S):
    r = az(i, p+20, S); W.jambas(c-g, c+g, z0, z1, w, not bal); W.cristal(c-g, c+g, z0, z1, az(i, p+50, S)); m = MARCO[k]
    if bal: W.lam(MR, c-g, c, z0, z1, .012-R_, uvr(BALCONERA), m); W.lam(MR, c, c+g, z0, z1, .012-R_, uvr(BALCONERA, True), m)
    else: W.lam(MR, c-g, c+g, z0, z1, .012-R_, uvr(VENTANA[int(S*7) % 4]), m)
    if postigos:                                                    # contraventanas abiertas contra la pared, o cerradas
        q = POSTIGO[int(S*3) % len(POSTIGO)]; x = (q[0]+q[1])/2; v = q[2]+.002, q[3]-.002; col = (.55, .33, .20) if S % 3 == 0 else (1, 1, 1)
        if r < .25: W.lam(MA, c-g, c+g, z0, z1, .03-R_, uvr(q), col)
        else: W.lam(MA, c-2*g, c-g, z0, z1, .035, uvr((q[0], x, *v)), col); W.lam(MA, c+g, c+2*g, z0, z1, .035, uvr((x, q[1], *v)), col)
    else:                                                           # persiana enrollable, cada vecino a su altura
        b = 0 if r < .22 else .25+.35*az(i, p+70, S) if r < .72 else 1.; b *= z1-z0
        if b > .05: W.lam(PE, c-g, c+g, z1-b, z1, .03-R_, [(0, b/1.6), (1, b/1.6), (1, 0), (0, 0)], (1.05, 1.03, .97) if k < 2 else (.45, .28, .17) if k < 4 else (.62, .62, .60))
def balcon(W, c, l, z, w, S, v=0.):
    v = v or (.62 if S % 3 else .95); g = .14; w = np.asarray(w)*.92; a = W.a; u0, u1 = c-l/2, c+l/2; b = BARANDA[int(S) % len(BARANDA)]; col = (.16, .16, .17) if S % 5 else (.55, .56, .55)
    W.caja(EN, u0, u1, z-g, z, 0, v, [(0, 0), (.7, 0), (.7, .05), (0, .05)], w); v -= .03
    for A, B, L in ((a(u0, z, v), a(u1, z, v), l), (a(u0, z, 0), a(u0, z, v), v), (a(u1, z, v), a(u1, z, 0), v)):
        P = [A, B, B+(0, 0, 1.), A+(0, 0, 1.)]; uv = [(0, b[1]), (L/2, b[1]), (L/2, b[0]), (0, b[0])]; W.M.quad(BA, P, uv, col); W.M.quad(BA, [P[1], P[0], P[3], P[2]], [uv[1], uv[0], uv[3], uv[2]], col)
def toldo(W, u0, u1, z, i, S):
    t = TOLDO[int(az(i, 91, S)*4)]; h = 1.15; a = W.a; c = (1, 1, 1) if t[0] < .3 or t[0] > .5 else ((.42, .10, .08), (.10, .22, .14), (.12, .18, .34))[int(S) % 3]; P = [a(u0, z-.55, h), a(u1, z-.55, h), a(u1, z, .03), a(u0, z, .03)]; k = (u1-u0)/3.2; uv = [(0, t[1]-.02), (k, t[1]-.02), (k, t[0]), (0, t[0])]
    W.M.quad(TO, P, uv, c); W.M.quad(TO, [P[1], P[0], P[3], P[2]], [uv[1], uv[0], uv[3], uv[2]], np.asarray(c)*.55); F = [a(u0, z-.8, h), a(u1, z-.8, h), P[1], P[0]]; f = [(0, t[1]), (k, t[1]), (k, t[1]-.03), (0, t[1]-.03)]; W.M.quad(TO, F, f, c); W.M.quad(TO, [F[1], F[0], F[3], F[2]], [f[1], f[0], f[3], f[2]], c)
def bajo(W, i, b, z0, w, zoc, S, viv, k, tda=False):
    """Planta baja: portal, garaje, comercio o ventana. Devuelve medio ancho y alto del hueco."""
    c, r = (i+.5)*b, az(i, 7, S); m = b/2-.22; viejo = S % 5 < 2
    if tda: t, g, h = "tienda", min(1.35, m), 2.5
    elif viv and r < .27: t, g, h = "garaje", min(1.35, m), 2.65
    elif viv and r < .47: t, g, h = "tienda", min(1.35, m), 2.65
    elif i == int(S) % k: t, g, h = "puerta", min(.52, m), 2.3
    else: t, g, h = "ventana", min(.55, m), 2.35
    if t == "puerta" and viejo and m > .8: g, h = .8, 2.6
    if g < .35: return 0, 0
    if t == "ventana": ventana(W, c, g, z0+1.05, z0+h, int(S) % 6, i, 9, w, False, False, S); W.liso(EN, c-g, c+g, z0, z0+1.05, w); return g, h
    W.jambas(c-g, c+g, z0, z0+h, w, False); q = az(i, 8, S); a = lambda L: L[int(q*len(L))]
    if t == "garaje": W.lam(*((MA, c-g, c+g, z0, z0+h, -R_, uvr(a(TABLAS+PORTON))) if viejo else (PU, c-g, c+g, z0, z0+h, -R_, uvr(a(ENROLLABLE)))), (1, 1, 1))
    elif t == "puerta":
        if g > .7: W.lam(MA, c-g, c+g, z0, z0+h, -R_, uvr(a(PORTON)), (1, 1, 1))
        else: W.lam(MA, c-g, c+g, z0, z0+h, -R_, uvr(a(PUERTA)), (1, 1, 1))
    else:
        if q < .3 and not tda: W.lam(PU, c-g, c+g, z0, z0+h, -R_, uvr(ENROLLABLE[int(q*9) % 2]), (1, 1, 1))            # cerrado
        else: W.cristal(c-g, c+g, z0, z0+h, az(i, 12, S), True); W.lam(MR, c-g, c+g, z0, z0+h, .012-R_, uvr(a(TIENDA)), MARCO[(0, 2, 4, 4)[int(S) % 4]])
        if tda: return g, h
        W.caja(EN, c-g-.1, c+g+.1, z0+h+.12, z0+h+.62, 0, .1, [(0, 0), (1, 0), (1, .2), (0, .2)], np.asarray(ROTULO[int(az(i, 14, S)*6)])/.72)
        if q > .45: toldo(W, c-g-.1, c+g+.1, z0+h+.08, i, S)
    return g, h
def fachada(M, P, Q, z0, n, H_, s, est, w, w2, w3, tdas=()):
    W = Muro(M, P, Q); l = W.l; Pz = lambda u0, u1, a, b, c: W.liso(EN, u0, u1, z0+a, z0+b, c)
    if est == 2 or l < 1.4: W.liso(PI if est == 2 else EN, 0, l, z0-4, z0+H_, w, 3.6 if est == 2 else 3.); return
    if est == 4:                                                    # cristal: Plaza Constitucion
        Pz(0, l, -4, .9, w2); Pz(0, l, H_-.5, H_, w2); k = max(1, round(l/1.6)); i = HUECOS.index("cristal")
        for j in range(k): W.lam(HU, l*j/k, l*(j+1)/k, z0+.9, z0+H_-.5, 0, [(i/NH, 1), ((i+1)/NH, 1), ((i+1)/NH, 0), (i/NH, 0)], (1, 1, 1))
        return
    if est == 3:                                                    # nave: peto de hormigon, chapa, portones y luz alta
        W.liso(EN, 0, l, z0-4, z0+1.1, (.62, .60, .56)); W.liso(CH, 0, l, z0+1.1, z0+H_, w); k = int(l//11); y = min(4.2, H_-1.)
        for j in range(k):
            c = l*(j+.5)/k; q = NAVE[int(az(j, 3, s)*4)]; W.caja(PU, c-2.1, c+2.1, z0, z0+y, 0, .04, uvr(q), (1, 1, 1), tapa=False); u = c+3.2
            if u+.5 < l: W.caja(MA, u-.45, u+.45, z0, z0+2.1, 0, .03, uvr(PUERTA[int(s) % 9]), (.8, .8, .8), tapa=False)
        if H_ > 5.2:
            for j in range(int(l//4.5)): c = l*(j+.5)/int(l//4.5); W.lam(VI, c-1.1, c+1.1, z0+H_-1.3, z0+H_-.5, .02, uvr((.1, .3, .52, .56)), (1, 1, 1)); W.lam(MR, c-1.1, c+1.1, z0+H_-1.3, z0+H_-.5, .032, uvr((.505, .995, .757, .868)), MARCO[4])
        return
    k = max(1, round(l/3.1)); b = l/k; pisos = n if n > 1 else 1; Pz(0, l, -4, 0, w3*.8); viejo = s % 5 < 2; postigos = n < 4 and s % 7 < 3; mk = int(s) % 6
    zoc = np.asarray(w3)*(.55 if s % 2 else .75); recer = s % 3 == 0; cb = w3 if pisos > 1 else w; alto = PB if pisos > 1 else H_
    corrido = n > 4 and s % 10 < 8 and l > 5                        # bloques de los años 60 a 80: balcones de lado a lado con toldo, como en la avenida Aragon
    sale = [b > 2 and (az(i//3, 5, s) < .62 if corrido else az(i, 5, s) < .45) for i in range(k)]
    import escena as e; P_, D_ = np.asarray(P, float)[:2], (np.asarray(Q, float)-P)[:2]/l; suelo = e.alt(P_+D_*((np.arange(k)+.5)*b)[:, None]+np.array([D_[1], -D_[0]])*1.2)
    libre = lambda i, p: z0+PB+p*H > suelo[i]+2.4                   # en cuesta, ningun balcon a la altura de la acera
    for i in range(k):
        c = (i+.5)*b; g, h_ = bajo(W, i, b, z0, cb, zoc, s, pisos > 1, k, any(u0 < c < u1 for u0, u1 in tdas)); lados = ((i*b, c-g), (c+g, (i+1)*b)) if g else ((i*b, (i+1)*b),)
        for u0, u1 in lados: Pz(u0, u1, 0, alto, cb); W.liso(PI if viejo else EN, u0, u1, z0, z0+.85, zoc if not viejo else LIN((.66, .58, .46)), 3., .025)      # zocalo
        if g: Pz(c-g, c+g, h_, alto, cb)
        col = w2 if est == 1 and az(i, 3, s) < .5 else w; bal = sale[i]; g = min(.62 if bal else .58, b/2-.2); top = PB+(pisos-1)*H
        if pisos == 1: continue
        Pz(i*b, c-g, PB, top, col); Pz(c+g, (i+1)*b, PB, top, col); y0 = PB      # machones enteros, de abajo arriba
        for p in range(pisos-1):
            y = PB+p*H; bal = sale[i] and libre(i, p); a0, a1 = (.05, 2.25) if bal else (.95, 2.2); ventana(W, c, g, z0+y+a0, z0+y+a1, mk, i, p, col, postigos and b > 4*g-.1, bal, s); Pz(c-g, c+g, y0, y+a0, col); y0 = y+a1
            if recer:                                                # recercado claro alrededor del hueco
                for u0, u1, v0, v1 in ((c-g-.13, c-g, a0, a1+.13), (c+g, c+g+.13, a0, a1+.13), (c-g, c+g, a1, a1+.13)): W.liso(EN, u0, u1, z0+y+v0, z0+y+v1, np.minimum(np.asarray(w)*1.35, 1.2), 3., .02)
            if bal and corrido:
                if az(i, p+61, s) < .30: toldo(W, c-b/2+.12, c+b/2-.12, z0+y+2.55, i, s//10)
            elif bal: balcon(W, c, min(2.3, b-.3), z0+y, col, s)
            elif not postigos and az(i, p+33, s) < .13: W.caja(CL, c-.42, c+.42, z0+y+.12, z0+y+.72, .06, .36, uvr((.190, .250, .078, .166)), (1, 1, 1), EN, (1.1, 1.1, 1.05))      # aire acondicionado
        Pz(c-g, c+g, y0, top, col); Pz(i*b, (i+1)*b, top, H_, w)
    if corrido and pisos > 1:
        for p in range(pisos-1):
            i = 0
            while i < k:
                j = i
                while j < k and sale[j] and libre(j, p): j += 1
                if j > i: balcon(W, (i+j)*b/2, (j-i)*b-.3, z0+PB+p*H, w, s, 1.05)
                i = j+1
    if pisos > 1:
        W.caja(EN, 0, l, z0+PB-.14, z0+PB-.02, 0, .05, [(0, 0), (l/3, 0), (l/3, .05), (0, .05)], np.asarray(w)*1.1)                                                                 # imposta sobre la planta baja
        if l > 4: u = .22 if s % 2 else l-.32; W.caja(EN, u, u+.1, z0+.05, z0+H_-.1, 0, .11, [(0, 0), (.03, 0), (.03, 2), (0, 2)], ((.50, .48, .44), (.30, .20, .13), (.72, .70, .66))[int(s) % 3], tapa=False)      # bajante
        if n < 5 and s % 4 < 3: v = .02 if s % 2 else .19; W.lam(CB, 0, l, z0+PB+.02, z0+PB+.34, .06, [(0, v+.16), (l/2, v+.16), (l/2, v), (0, v)], (.42, .41, .40))                # cables grapados
