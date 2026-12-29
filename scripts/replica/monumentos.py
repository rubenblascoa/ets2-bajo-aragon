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
