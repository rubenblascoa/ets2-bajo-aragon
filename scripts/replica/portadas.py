"""Santa María la Mayor, Lonja, Ayuntamiento y castillo: portadas, arcos, torres y ventanas puestos delante de los cuerpos del Catastro.
Planta: Catastro y ortofoto PNOA (CC BY 4.0 scne.es). Forma y colores, mirando fotos libres de Wikimedia Commons (CREDITOS.md); los altos, estimados a ojo. Nada copiado."""
import numpy as np, escena as e, monumentos
C = e.h; PIE, CLA, OSC, MAD, NEG = C("D9B685"), C("E6CA9E"), C("B08D62"), C("5A3B27"), (.05, .045, .045)
class Cara:
    """Pared entre P y Q vista desde fuera (P a la izquierda). Un punto es (u a lo largo, h hacia fuera, z alto)."""
    def __init__(s, M, P, Q): s.M, s.P = M, np.array(P, float); d = np.array(Q, float)-s.P; s.l = float(np.hypot(*d)); s.d = d/s.l; s.f = np.array([s.d[1], -s.d[0]]); t = s.P+s.d*np.linspace(0, s.l, 9)[:, None]+s.f; g = e.alt(t); s.lo, s.hi = float(g.min()), float(g.max())
    def p(s, u, h, z): return np.array([*(s.P+s.d*u+s.f*h), z])
    def q(s, a, b, c, d, k, col): s.M.tri([s.p(*a), s.p(*b), s.p(*c), s.p(*a), s.p(*c), s.p(*d)], k, col)
    def caja(s, u0, u1, h0, h1, z0, z1, k, col): c = s.P+s.d*(u0+u1)/2+s.f*(h0+h1)/2; s.M.caja(c, *s.d, u1-u0, h1-h0, z0, z1, k, col)
    def panel(s, u0, u1, z0, z1, h, huecos, k, col, fondo=NEG, hb=.03):
        """Pared a h metros con huecos de verdad. hueco: (centro, medio ancho, pie, arranque, tipo): r recto, m medio punto, a apuntado."""
        alto = lambda x, w, za, t: za if t == "r" else za+np.sqrt(max(0., w*w-x*x)) if t == "m" else za+np.sqrt(max(0., 4*w*w-(abs(x)+w)**2))
        u = u0
        for c, w, zb, za, t in sorted(huecos):
            assert c-w >= u-1e-6 and c+w <= u1+1e-6, (c, w, u, u1); s.q((u, h, z0), (c-w, h, z0), (c-w, h, z1), (u, h, z1), k, col); n = 1 if t == "r" else 12; X = np.linspace(-w, w, n+1) if t == "r" else -w*np.cos(np.linspace(0, np.pi, n+1)); Z = [alto(x, w, za, t) for x in X]
            assert max(Z) < z1, (max(Z), z1)
            if zb > z0: s.q((c-w, h, z0), (c+w, h, z0), (c+w, h, zb), (c-w, h, zb), k, col); s.q((c-w, h, zb), (c+w, h, zb), (c+w, hb, zb), (c-w, hb, zb), 3, col)
            for a, b, za_, zb_ in zip(X, X[1:], Z, Z[1:]): s.q((c+a, h, za_), (c+b, h, zb_), (c+b, h, z1), (c+a, h, z1), k, col); s.q((c+a, hb, za_), (c+b, hb, zb_), (c+b, h, zb_), (c+a, h, za_), 3, OSC); s.q((c+a, hb, zb), (c+b, hb, zb), (c+b, hb, zb_), (c+a, hb, za_), 3, fondo)
            s.q((c-w, h, zb), (c-w, hb, zb), (c-w, hb, za), (c-w, h, za), 3, OSC); s.q((c+w, hb, zb), (c+w, h, zb), (c+w, h, za), (c+w, hb, za), 3, OSC); u = c+w
        s.q((u, h, z0), (u1, h, z0), (u1, h, z1), (u, h, z1), k, col)
        s.q((u0, 0, z0), (u0, h, z0), (u0, h, z1), (u0, 0, z1), k, col); s.q((u1, h, z0), (u1, 0, z0), (u1, 0, z1), (u1, h, z1), k, col); s.q((u0, h, z1), (u1, h, z1), (u1, 0, z1), (u0, 0, z1), 3, col)
    def arquivolta(s, c, w, za, t, g, h, col):
        """Moldura que sigue el arco por fuera, g de ancho."""
        r = lambda x, w_: np.sqrt(max(0., w_*w_-x*x)) if t == "m" else np.sqrt(max(0., 4*w_*w_-(abs(x)+w_)**2)); k = -np.cos(np.linspace(0, np.pi, 13))
        for a, b in zip(k, k[1:]): s.q((c+a*w, h, za+r(a*w, w)), (c+b*w, h, za+r(b*w, w)), (c+b*(w+g), h, za+r(b*(w+g), w+g)), (c+a*(w+g), h, za+r(a*(w+g), w+g)), 3, col)
        for a in (-1, 1): s.caja(c+a*(w+g/2)-g/2, c+a*(w+g/2)+g/2, h-.12, h, za-1.2, za, 3, col)
    def ventana(s, c, z, w, a, h=0., marco=CLA, col=NEG):
        s.q((c-w, h+.05, z), (c+w, h+.05, z), (c+w, h+.05, z+a), (c-w, h+.05, z+a), 3, col); g = .18
        for u0, u1, z0, z1 in ((c-w-g, c-w, z, z+a), (c+w, c+w+g, z, z+a), (c-w-g-.08, c+w+g+.08, z+a, z+a+.26), (c-w-g-.08, c+w+g+.08, z-.2, z)): s.caja(u0, u1, h, h+.16, z0, z1, 3, marco)
        s.caja(c-.04, c+.04, h+.04, h+.09, z, z+a, 3, MAD)
def prisma(M, c, r, z0, z1, k, col, n=8, r1=None, giro=np.pi/8):
    """Fuste, tambor o chapitel de n lados; r1 es el radio de arriba."""
    r1 = r if r1 is None else r1; t = giro+np.arange(n+1)*2*np.pi/n; u = np.stack([np.cos(t), np.sin(t)], 1); c = np.asarray(c, float); b, a = c+u*r, c+u*r1; f = lambda q, z: [*q, z]
    for i in range(n):
        M.tri([f(b[i], z0), f(b[i+1], z0), f(a[i+1], z1), f(b[i], z0), f(a[i+1], z1), f(a[i], z1)] if r1 > .01 else [f(b[i], z0), f(b[i+1], z0), f(c, z1)], k, col)
        if r1 > .01: M.tri([f(c, z1), f(a[i], z1), f(a[i+1], z1)], 3, col)
def lados(M, c, r, n=8, giro=np.pi/8):
    t = giro+np.arange(n+1)*2*np.pi/n; u = np.asarray(c)+np.stack([np.cos(t), np.sin(t)], 1)*r; return [Cara(M, u[i], u[i+1]) for i in range(n)]
def bola(M, c, z, s=1.): prisma(M, c, .35*s, z, z+.5*s, 3, CLA, 6); prisma(M, c, .3*s, z+.5*s, z+2.2*s, 3, CLA, 6, 0.)
def banderas(M, c, d, z):
    """España y Aragon en el balcon del Ayuntamiento."""
    for k, L in ((-1.3, [(.62, .03, .05), (.95, .70, .05), (.95, .70, .05), (.62, .03, .05)]), (1.3, [(.93, .68, .05), (.62, .03, .05)]*4+[(.93, .68, .05)])):
        p = np.asarray(c)+np.asarray(d)*k; q = p+np.array([d[1], -d[0]])*1.5; M.caja(p, 1, 0, .06, .06, z-.4, z+2.6, 3, (.8, .8, .8)); n = len(L)
        for i, col in enumerate(L): z0 = z+1.2+1.3*i/n; [M.pared(a, b, z0, z0+1.3/n, 3, col) for a, b in ((p, q), (q, p))]
# --- Santa María ---------------------------------------------------------------------------------------------------------------------------------------
T1, T2 = np.array([-.8, 82.6]), np.array([20., 106.4])                  # torres de la portada (centros), medidas en la ortofoto
def torre_portada(M, c, d, z):
    M.caja(c, *d, 7.4, 7.4, z-4, z+25, 1, PIE); M.caja(c, *d, 8.3, 8.3, z+15.2, z+16.4, 3, CLA); M.caja(c, *d, 8.5, 8.5, z+25, z+26.2, 3, CLA)
    n = np.array([-d[1], d[0]])
    for sx in (-1, 1): [bola(M, c+d*sx*3.4+n*sy*3.4, z+26.2, 1.5) for sy in (-1, 1)]
    for a in (d, n, -d, -n): b = np.array([-a[1], a[0]]); w = Cara(M, c+a*3.7-b*3.7, c+a*3.7+b*3.7); w.ventana(3.7, z+18.4, .75, 3.); w.ventana(3.7, z+8, .6, 2.)
    prisma(M, c, 3.3, z+26.2, z+35, 3, PIE); prisma(M, c, 3.9, z+35, z+35.9, 3, CLA); prisma(M, c, 2.7, z+35.9, z+37.2, 3, PIE, 8, 2.2); prisma(M, c, 2.1, z+37.2, z+40, 3, PIE); prisma(M, c, 2.6, z+40, z+40.6, 3, CLA); prisma(M, c, 2., z+40.6, z+43.6, 3, OSC, 8, .4); bola(M, c, z+43.6, 1.2)
    for w in lados(M, c, 3.3): w.panel(.25, w.l-.25, z+27, z+34, .12, [(w.l/2, .62, z+28.4, z+31.8, "m")], 3, PIE)
def iglesia(M):
    A, B = T1, T2; d = (B-A)/np.hypot(*(B-A)); f = np.array([d[1], -d[0]]); w = Cara(M, A+d*3.8+f*2.6, B-d*3.8+f*2.6); z = w.hi-.1; L = w.l; m = L/2; z0 = w.lo-3
    for c in (A, B): torre_portada(M, c, d, z)
    # portada: gran arco con la puerta al fondo, columnas pareadas, cornisas y remate ondulado
    w.panel(0, L, z0, z+24.5, 2., [(m, 4.9, z+.6, z+13.6, "m")], 1, PIE, fondo=CLA); w.arquivolta(m, 4.9, z+13.6, "m", .8, 2.12, CLA); w.caja(m-6, m+6, 2, 4.2, z0, z+.3, 3, OSC); w.caja(m-5.2, m+5.2, 2, 3.4, z+.3, z+.6, 3, OSC)
    w.panel(m-3.1, m+3.1, z+.5, z+8.6, .5, [(m, 1.45, z+.6, z+3.9, "m")], 3, PIE, fondo=MAD, hb=.1); w.caja(m-3.5, m+3.5, .3, 1.1, z+8.6, z+9.3, 3, CLA); w.ventana(m, z+10.6, .9, 3.2, .05); [w.caja(m+x-.3, m+x+.3, .5, 1., z+.6, z+8.6, 3, CLA) for x in (-2.4, 2.4)]
    for x in (-13.2, -10.8, -7., 7., 10.8, 13.2):
        if not .9 < m+x < L-.9: continue
        c = w.P+w.d*(m+x)+w.f*2.75; w.caja(m+x-.95, m+x+.95, 2, 3.7, z0, z+2.6, 3, OSC); prisma(M, c, .72, z+2.6, z+14.2, 3, CLA, 10); w.caja(m+x-.95, m+x+.95, 2, 3.7, z+14.2, z+15.2, 3, CLA)
        prisma(M, w.P+w.d*(m+x)+w.f*2.5, .5, z+16.6, z+21.6, 3, CLA, 8)
    for u0, u1 in ((0, m-5.8), (m+5.8, L)): w.caja(u0, u1, 1.9, 3.9, z+15.2, z+16.6, 3, CLA)
    w.caja(0, L, 1.9, 3.5, z+21.8, z+22.8, 3, CLA); w.caja(0, L, 1.9, 3.1, z+24.1, z+24.8, 3, CLA)
    for x in (-9., 9.): w.ventana(m+x, z+5.6, .8, 2.6, 2.); w.ventana(m+x, z+17.8, .7, 2., 2.)
    R = [(-L/2, 24.8), (-10.5, 24.8), (-9.6, 26.6), (-7.2, 26.2), (-5.6, 28.8), (-3.4, 29.), (-2.2, 31.2), (0, 32.)]; R += [(-x, y) for x, y in R[-2::-1]]                         # remate mixtilineo
    for (a, y0), (b, y1) in zip(R, R[1:]): p, q = m+a, m+b; w.q((p, 2, z+24.5), (q, 2, z+24.5), (q, 2, z+y1), (p, 2, z+y0), 3, PIE); w.q((q, .8, z+24.5), (p, .8, z+24.5), (p, .8, z+y0), (q, .8, z+y1), 3, PIE); w.q((p, 2.1, z+y0), (q, 2.1, z+y1), (q, .7, z+y1), (p, .7, z+y0), 3, CLA)
    for x, y in ((-10.5, 24.8), (-5.9, 28.3), (0, 32), (5.9, 28.3), (10.5, 24.8)): bola(M, w.P+w.d*(m+x)+w.f*1.4, z+y, 1.4)
    w.caja(m-1.5, m+1.5, 2, 2.3, z+25.6, z+28.4, 3, CLA)
    # torre gotica, cimborrio de tejas azules y blancas, y linterna
    P = lambda x, y: e.en(e.SM_, x-300, y-300, .2333); c = P(195, 215); g = 11.; M.caja(c, 1, 0, g, g, z-4, z+36, 1, PIE)
    for a in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        a = np.array(a, float); b = np.array([-a[1], a[0]]); v = Cara(M, c+a*g/2-b*g/2, c+a*g/2+b*g/2)
        for y0, y1 in ((25.5, 34.6), (13.5, 22.)): v.panel(.6, g-.6, z+y0, z+y1, .2, [(g/2-1.9, .85, z+y0+1.6, z+y1-3.4, "a"), (g/2+1.9, .85, z+y0+1.6, z+y1-3.4, "a")], 1, PIE)
        for y in (12.4, 23.6, 35.2): v.caja(-.3, g+.3, 0, .35, z+y, z+y+.6, 3, CLA)
        [v.caja(k*g/7+.25, k*g/7+1.1, -.5, .1, z+36, z+37.3, 3, PIE) for k in range(7)]
    M.caja(c, 1, 0, .14, .14, z+36, z+43, 3, NEG); c = P(270, 110); prisma(M, c, 9.2, z+17, z+20, 3, PIE); prisma(M, c, 8.3, z+20, z+28.4, 3, PIE); prisma(M, c, 8.9, z+28.4, z+29.2, 3, CLA)
    for v in lados(M, c, 8.3): v.ventana(v.l/2, z+22., .8, 4.)
    t = np.linspace(0, 2*np.pi, 33); s = np.linspace(0, np.pi/2*.9, 9); az, bl = C("4D6A96"), C("DEDCD2"); K = lambda i, j: [*(c+8.4*np.cos(s[j])*np.array([np.cos(t[i]), np.sin(t[i])])), z+29.2+7.6*np.sin(s[j])]
    for i in range(32):
        for j in range(8): M.tri([K(i, j), K(i+1, j), K(i+1, j+1), K(i, j), K(i+1, j+1), K(i, j+1)], 3, bl if i % 4 == 0 or (i+j) % 4 == 0 else az)
    prisma(M, c, 1.7, z+36.3, z+39.6, 3, PIE); prisma(M, c, 1.9, z+39.6, z+42, 3, az, 8, .2); [v.ventana(v.l/2, z+37.2, .3, 1.7) for v in lados(M, c, 1.7)]; monumentos.piedra(M)
# --- Lonja y Ayuntamiento ------------------------------------------------------------------------------------------------------------------------------
LONJA = ((-3.15, 26.4), (3.15, 49.8)); AYTO = ((6.85, 20.55), (-3.58, 26.14)); ALERO = 351.7      # el alero corre a la misma altura en los dos
def plaza(M):
    w = Cara(M, *LONJA); L = w.l; g = w.hi; z0 = w.lo-2; a = L/3; H = []; w.caja(0, L, 0, 1.3, z0, g+.5, 3, OSC)
    k = [(a*(i+.5), a/2-.75, g+.5, g+3.6, "a") for i in range(3)]; w.panel(0, L, z0, ALERO-4.3, 1.25, k, 1, PIE, fondo=C("8C6A48"), hb=.05); [w.arquivolta(*x[:2], x[3], "a", .45, 1.36, CLA) for x in k]
    for i in range(3): w.ventana(a*(i+.5), g+4.6, .6, 1.3, .05); w.ventana(a*(i+.5)-1.2, g+.6, .7, 2.2, .05, col=MAD)
    n = 12; b = L/n; w.caja(-.1, L+.1, 0, 1.5, ALERO-4.4, ALERO-4., 3, CLA); w.panel(0, L, ALERO-4., ALERO-.7, 1.25, [(b*(i+.5), b/2-.24, ALERO-3.3, ALERO-2., "m") for i in range(n)], 3, PIE); w.caja(-.1, L+.1, 0, 1.45, ALERO-.8, ALERO-.45, 3, CLA); w.caja(-.4, L+.4, -.3, 2.2, ALERO-.45, ALERO-.1, 3, MAD)
    w = Cara(M, *AYTO); L = w.l; m = L/2; g = w.hi; z0 = w.lo-2; x = L*.32; k = 1.25
    w.panel(0, L, z0, g+5.4, .35, [(m, k, g-.05, g+2.7, "m"), (m-x, .85, g+1.3, g+3.2, "r"), (m+x, .85, g+1.3, g+3.2, "r")], 1, OSC, fondo=MAD); w.arquivolta(m, k, g+2.7, "m", .4, .47, CLA)
    y = ALERO-4.1; w.panel(0, L, g+5.4, y, .35, [(m-x, .75, g+6.5, g+8.6, "r"), (m+x, .75, g+6.5, g+8.6, "r")], 1, PIE, fondo=C("31404E")); w.caja(-.1, L+.1, 0, .7, g+5.2, g+5.6, 3, CLA); w.caja(-.1, L+.1, 0, .8, y-.35, y, 3, CLA); w.caja(m-1.1, m+1.1, .35, .6, g+6.2, min(g+8.8, y-.6), 3, CLA)
    for u in (.25, m-x-1.4, m-1.7, m+1.7, m+x+1.4, L-.25): u = min(max(u, .25), L-.25); w.caja(u-.2, u+.2, .35, .6, g+5.6, y-.35, 3, CLA)
    for s in (-1, 1): c = m+s*x; M.tri([w.p(c-1.2, .62, g+8.9), w.p(c+1.2, .62, g+8.9), w.p(c, .62, g+9.7)], 3, CLA)      # frontones
    b = L/5; w.panel(0, L, y, ALERO-.6, .35, [(b*(i+.5), b/2-.16, y+1., ALERO-2.35, "m") for i in range(5)], 3, PIE); w.caja(-.4, L+.4, -.3, 1.5, ALERO-.6, ALERO-.2, 3, MAD); banderas(M, w.P+w.d*m+w.f*.7, w.d, y+.6); monumentos.piedra(M)
# --- Castillo de los Calatravos (Parador) --------------------------------------------------------------------------------------------------------------
CAST = "1083205YL4418C"
def castillo(M):
    for r, ed, n, q in e.B:
        if r != CAST: continue
        c = q[0].mean(0); H = e.alto(r, n, c); z = float(np.median(e.alt(q[0]))); torre = H > 17; homenaje = H > 22
        for a in q[:1]:
            for P, Q in zip(a, np.roll(a, -1, 0)):
                l = float(np.hypot(*(Q-P)))
                if l < 3.2: continue
                w = Cara(M, P, Q); m = w.P+w.d*l/2+w.f*1.2
                if e.hay(m) and not torre: continue
                base = 13.6 if torre and e.hay(m) else 0.; top = z+H
                if homenaje:
                    [w.ventana(l/2, z+y, .4, 1.8) for y in (8., 17.) if y > base]; k = max(3, round(l/1.5)); [w.caja(l*(i+.22)/k, l*(i+.78)/k, -.5, .1, top, top+1.2, 3, PIE) for i in range(k)]; continue
                k = max(1, int(l/(3. if torre else 4.2)))
                if H > 12:
                    for y in ((3.2, 6.8, 10.6) if torre else (2.6, 6.2)):
                        if y >= base: [w.ventana(l*(i+.5)/k, z+y, .55, 1.6) for i in range(k)]
                    g = max(2, int((l-.6)/1.7)); b = (l-.6)/g; w.panel(.3, l-.3, top-3.2, top-.7, .16, [(.3+b*(i+.5), .48, top-2.7, top-1.7, "m") for i in range(g)], 3, PIE); w.caja(0, l, 0, .3, top-3.5, top-3.2, 3, CLA)
                else: [w.ventana(l*(i+.5)/k, z+4.6, .3, 1.7) for i in range(k)]
                w.caja(-.1, l+.1, -.2, .55, top-.45, top-.05, 3, OSC)
    monumentos.piedra(M)
