"""Hitos pedidos por Rubén que las bases de datos traen mal o no traen: los cuatro torreones del Corcho y la Fuente de los 72 caños.
Planta: OpenStreetMap (ODbL) y ortofoto PNOA (CC BY 4.0 scne.es). Altos y detalles, a ojo mirando fotos; nada copiado."""
import numpy as np, escena as e
PIEDRA, SOMBRA, OSCURO = e.h("CDA873"), e.h("B08F60"), (.05, .045, .04)
# planta en sentido contrario al reloj (este, norte), alto sobre la calle, lado de la puerta hacia el este
TORRES = [([(-280.6, 44.7), (-275.5, 45.1), (-275.5, 52.), (-281.1, 51.3)], 11.5), ([(-282.7, 94.3), (-277.8, 94.5), (-277.8, 100.9), (-282.9, 100.7)], 11.5),
          ([(-274.2, 1.), (-268.8, 1.6), (-270.2, 7.7), (-275.2, 7.1)], 11.5), ([(-262.4, -47.6), (-256.7, -48.4), (-259.5, -36.5), (-265., -37.4)], 12.5)]
def es_torre(c): return any(np.hypot(*(np.mean(p, 0)-c)) < 3. for p, _ in TORRES)
def cuad(M, a, b, c, d, k, col): l, h = np.hypot(*(b-a)[:2]), d[2]-a[2]; M.tri([a, b, c, a, c, d], k, col, [(0, 0), (l, 0), (l, h), (0, 0), (l, h), (0, h)])
def piedra(M):
    """La simulacion pide a cada pared de sillares sus medidas (como en la iglesia)."""
    for k, d in zip(M.k, M.d):
        if k[0] == 1 and not d.any(): d[:] = (5, 1, 5, 2)
def en(p, z): return np.array([*p, z])
def torreon(M, P, H):
    P = np.array(P); assert e.area(P) > 0; c = P.mean(0); g = float(max(e.alt(P))); z0, z1 = g-7., g+H; q = lambda i, z: c+(P[i % 4]-c)*(1-.055*(z-g)/H)          # muros un poco inclinados hacia dentro
    for i in range(4):
        cuad(M, en(q(i, z0), z0), en(q(i+1, z0), z0), en(q(i+1, z1-1.7), z1-1.7), en(q(i, z1-1.7), z1-1.7), 1, PIEDRA)
        a, b = q(i, z1), q(i+1, z1); l = np.hypot(*(b-a)); u = (b-a)/l; n = np.array([u[1], -u[0]]); M.caja((a+b)/2-n*.2, *u, l, .42, z1-1.7, z1-.9, 3, PIEDRA)                  # pretil
        m = max(4, round(l/1.35)); [M.caja(a+u*(l*(k+.5)/m)-n*.2, *u, l/m*.56, .42, z1-.9, z1, 3, PIEDRA) for k in range(m)]                             # almenas
        for t, z in ((.5, .42), (.5, .70)): s = q(i, g+H*z)*(1-t)+q(i+1, g+H*z)*t+n*.02; M.pared(s-u*.07, s+u*.07, g+H*z-.45, g+H*z+.45, 3, OSCURO)     # saeteras
        if n[0] > .8: s = q(i, g)*.55+q(i+1, g)*.45+n*.03; M.pared(s-u*.62, s+u*.62, g-.1, g+2.35, 3, SOMBRA); s = s+n*.02; M.pared(s-u*.5, s+u*.5, g-.1, g+2.2, 3, OSCURO)
    M.tri([en(q(i, z1), z1-1.6) for i in (0, 1, 2, 0, 2, 3)], 3, SOMBRA)
    M.caja(c, 1, 0, .09, .09, z1-1.6, z1+3.2, 3, (.6, .6, .6)); d = np.array([.55, -.83]); x = np.linspace(0, 2., 7); F = c+np.outer(x, d)+np.outer(.12*np.sin(x*3.3), (d[1], -d[0]))      # bandera de Aragon: nueve franjas
    for i in range(6):
        for k in range(9): h0 = z1+1.8+k*1.35/9; [M.pared(*v, h0, h0+1.35/9, 3, (.93, .68, .05) if k % 2 == 0 else (.62, .03, .05)) for v in ((F[i], F[i+1]), (F[i+1], F[i]))]
def torreones(M): [torreon(M, *t) for t in TORRES]; piedra(M)
FU, FD, LARGO = np.array([-405.6, 231.9]), np.array([.924, -.382]), 24.4      # centro, direccion y largo del pilon
def fuente72(M):
    """Muro con 35 cabezas de leon a cada lado y una en cada punta (72), pilon alrededor y pilar con escudo en el centro."""
    u, v = FD, np.array([-FD[1], FD[0]]); L, A = LARGO, 3.3; g = float(np.median(e.alt(FU+np.outer(np.linspace(-L/2, L/2, 9), u)))); p = lambda x, y: FU+u*x+v*y
    for x, y, l, a in ((0, A/2-.17, L, .34), (0, .17-A/2, L, .34), (L/2-.17, 0, .34, A-.68), (.17-L/2, 0, .34, A-.68)): M.caja(p(x, y), *u, l, a, g-.8, g+.5, 1, PIEDRA); M.caja(p(x, y), *u, l+.08, a+.08, g+.5, g+.6, 3, PIEDRA)
    M.tri([en(p(x*(L/2-.3), y*(A/2-.3)), g+.4) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1))], 3, (.10, .12, .06))
    l = L-2.2; M.caja(FU, *u, l, .95, g, g+1.5, 1, PIEDRA); M.caja(FU, *u, 3.4, 1.55, g, g+1.55, 1, PIEDRA)
    for l_, a, z in ((l+.24, 1.2, 1.5), (3.65, 1.8, 1.55)): M.caja(FU, *u, l_, a, g+z, g+z+.16, 3, PIEDRA); M.caja(FU, *u, l_-.3, a-.4, g+z+.16, g+z+.32, 3, PIEDRA)
    for b, z0, z1 in ((1.25, 1.85, 2.15), (.85, 2.15, 3.75), (1.08, 3.75, 3.95), (.9, 3.95, 4.08)): M.caja(FU, *u, b, b, g+z0, g+z1, 3, PIEDRA)
    for s in (1, -1): f = p(0, s*.44); M.pared(f-u*s*-.2, f+u*s*-.2, g+2.85, g+3.4, 3, (.35, .31, .25))
    n = 0
    def cano(q, d):
        nonlocal n; n += 1; t = np.array([-d[1], d[0]]); M.caja(q+d*.09, *d, .2, .19, g+.98, g+1.19, 3, (.12, .10, .08))
        M.tri([en(q+d*.012-t*.17, g+.4), en(q+d*.012+t*.17, g+.4), en(q+d*.012, g+1.0)], 3, (.09, .08, .04)); w = [(.2, 1.05), (.36, .95), (.48, .72), (.54, .42)]
        for (a, za), (b, zb) in zip(w, w[1:]): c = [en(q+d*a-t*.014, g+za), en(q+d*b-t*.014, g+zb), en(q+d*b+t*.014, g+zb), en(q+d*a+t*.014, g+za)]; cuad(M, *c, 3, (.75, .8, .82)); cuad(M, *c[::-1], 3, (.75, .8, .82))
    for s in (1, -1):
        for k in range(35): x = (k-17)*l/35; cano(p(x, s*(.775 if abs(x) < 1.7 else .475)), v*s)
        cano(p(s*l/2, 0), u*s)
    assert n == 72; piedra(M)
# --- estatuas. Sitio: OpenStreetMap. Postura, altos y colores, a ojo mirando fotos; hacia donde miran es una suposicion
BRONCE, PATINA, OXIDO, GRIS = (.29, .26, .20), (.17, .31, .30), (.44, .23, .14), (.56, .54, .50)
ESTATUAS = {"alc_tambori": (120.4, -119.2), "alc_mujer": (-446.2, 181.8), "alc_canto": (128.6, -47.1)}
def miembro(M, P, R, col, n=9):
    """Tubo que pasa por los puntos P con los radios R (uno, o dos si es ovalado), cerrado por las puntas."""
    P = np.array(P, float); A = []; lado = np.array([0, 1., 0]); an = np.linspace(0, 2*np.pi, n+1)
    for i, p in enumerate(P):
        t = P[min(i+1, len(P)-1)]-P[max(i-1, 0)]; t /= np.linalg.norm(t); u = lado-t*(lado@t) if abs(lado@t) < .95 else np.array([1., 0, 0])-t*t[0]; u /= np.linalg.norm(u); v = np.cross(t, u); a, b = np.broadcast_to(R[i], 2); A.append(p+np.outer(np.cos(an), u)*a+np.outer(np.sin(an), v)*b)
    for a, b in zip(A, A[1:]): [M.tri([a[i], a[i+1], b[i+1], a[i], b[i+1], b[i]], 3, col) for i in range(n)]
    for i in range(n): M.tri([P[-1], A[-1][i], A[-1][i+1]], 3, col); M.tri([P[0], A[0][i+1], A[0][i]], 3, col)
class Figura:
    """Dibuja en medidas propias (delante, izquierda, alto), y las lleva a su sitio, rumbo y tamaño."""
    def __init__(s, M, c, z, rumbo, k=1.): g = np.radians(rumbo); s.M, s.k, s.o = M, k, np.array([*c, z]); s.B = np.array([[np.cos(g), np.sin(g), 0], [-np.sin(g), np.cos(g), 0], [0, 0, 1.]])
    def tubo(s, P, R, col, n=9): miembro(s.M, s.o+np.array(P, float)@s.B*s.k, [np.array(r)*s.k for r in R], col, n)
    def cabeza(s, x, z, col, r=.125): s.tubo([(x, 0, z-r*1.3), (x, 0, z-r*.7), (x, 0, z), (x, 0, z+r*.8), (x, 0, z+r*1.25)], [r*.45, r*.85, r, r*.75, r*.2], col)
def tamborilero(M, c, z, rumbo, k, col):
    """De pie, con tunica hasta el suelo, la cabeza cubierta y el tambor delante. 2,5 m con k = 1."""
    f = Figura(M, c, z, rumbo, k); f.tubo([(0, 0, 0), (0, 0, .5), (0, 0, 1.35), (0, 0, 1.9), (0, 0, 2.06), (0, 0, 2.16)], [(.36, .33), (.30, .26), (.21, .17), (.31, .19), (.2, .14), .08], col); f.cabeza(.03, 2.32, col)
    f.tubo([(-.02, 0, 2.5), (-.1, 0, 2.36), (-.17, 0, 2.05), (-.2, 0, 1.55)], [(.08, .05), (.16, .08), (.17, .06), (.15, .04)], col)      # el paño que cae por la espalda
    for s in (1, -1): f.tubo([(0, s*.28, 1.94), (.08, s*.40, 1.55), (.40, s*.26, 1.52)], [.09, .075, .05], col); f.tubo([(.36, s*.3, 1.54), (.52, s*.02, 1.44)], [.018, .018], col, 5)      # brazos y palillos
    t = np.array([.18, 0, .98]); p = np.array([.44, 0, 1.2]); q = lambda a, r, c_=col: f.tubo([p+t*a[0], p+t*a[1]], [r, r], c_, 14); q((-.17, .17), .27); q((-.19, -.13), .295); q((.13, .19), .295)
def tambori(M): c = np.array(ESTATUAS["alc_tambori"]); z = float(e.alt(c[None])[0]); M.caja(c, 1, 0, 1.3, 1.3, z-1, z+.25, 3, PIEDRA); tamborilero(M, c, z+.25, -60, 1., PATINA); piedra(M)
def mujer(M):
    """Mujer caminante: muy alta y delgada, con un pie delante, sobre un arco de hierro."""
    c = np.array(ESTATUAS["alc_mujer"]); z = float(e.alt(c[None])[0]); x = np.linspace(-1.5, 1.5, 9); f = Figura(M, c, z, 180)
    for a, b in zip(x, x[1:]): h = .75*(1-((a+b)/3)**2)+.1; M.caja(c+((a+b)/2, 0), 1, 0, b-a+.05, .6, z+h-.25, z+h, 3, OXIDO)
    M.caja(c, 1, 0, .5, .5, z-1, z+.7, 3, OXIDO); f = Figura(M, c, z+.8, 180)
    f.tubo([(.42, .08, 0), (.24, .09, .95), (.02, .09, 1.85)], [.06, .085, .13], BRONCE); f.tubo([(-.38, -.08, 0), (-.16, -.09, .95), (0, -.09, 1.85)], [.06, .085, .13], BRONCE); [f.tubo([(a-.08, s*.08, .04), (a+.2, s*.08, .03)], [.055, .035], BRONCE) for a, s in ((.42, 1), (-.38, -1))]
    f.tubo([(0, 0, 1.75), (0, 0, 2.0), (0, 0, 2.35), (0, 0, 2.85), (0, 0, 2.98), (0, 0, 3.12)], [(.2, .14), (.19, .13), (.13, .1), (.21, .12), (.12, .08), .055], BRONCE); f.cabeza(.02, 3.28, BRONCE)
    [f.tubo([(0, s*.22, 2.86), (-.03, s*.27, 2.35), (.04, s*.25, 1.85)], [.055, .045, .03], BRONCE) for s in (1, -1)]
def canto(M):
    """Canto a la Vida: una figura de pie que levanta a un niño, sobre un zocalo de piedra."""
    c = np.array(ESTATUAS["alc_canto"]); z = float(e.alt(c[None])[0]); M.caja(c, 1, 0, 2.2, 1.6, z-1, z+.9, 1, PIEDRA); M.caja(c, 1, 0, 2.3, 1.7, z+.9, z+1.0, 3, PIEDRA); M.caja(c, 1, 0, .9, .8, z+1.0, z+1.15, 3, BRONCE); f = Figura(M, c, z+1.15, -90)
    [f.tubo([(.06*s, .12*s, 0), (.07, .12*s, .5), (0, .1*s, 1.0)], [.07, .09, .13], BRONCE) for s in (1, -1)]; f.tubo([(0, 0, .92), (-.02, 0, 1.15), (.02, 0, 1.55), (.02, 0, 1.68), (.02, 0, 1.78)], [(.2, .15), (.17, .13), (.22, .14), (.13, .1), .06], BRONCE); f.cabeza(-.01, 1.93, BRONCE)
    [f.tubo([(.02, s*.21, 1.58), (.24, s*.2, 1.85), (.34, s*.1, 2.2)], [.065, .055, .04], BRONCE) for s in (1, -1)]
    f.tubo([(.36, 0, 2.12), (.34, 0, 2.3), (.3, 0, 2.52), (.3, 0, 2.58)], [(.1, .09), (.1, .08), (.11, .08), .04], BRONCE); f.cabeza(.29, 2.7, BRONCE, .095); [f.tubo([(.36, s*.05, 2.15), (.5, s*.09, 1.98), (.42, s*.09, 1.78)], [.05, .04, .025], BRONCE) for s in (1, -1)]; [f.tubo([(.3, s*.1, 2.5), (.38, s*.24, 2.62), (.42, s*.3, 2.78)], [.035, .03, .02], BRONCE) for s in (1, -1)]
    piedra(M)
