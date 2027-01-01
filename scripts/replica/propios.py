"""Edificios de Alcañiz que el Catastro no trae o que con las fachadas comunes no se reconocen: estacion de autobuses, hospital comarcal y hospital nuevo.
Plantas: OpenStreetMap (ODbL) y Catastro; sitio de la explanada, ortofoto PNOA (CC BY 4.0 scne.es). Colores y formas, mirando fotos de prensa; altos y reparto de ventanas, estimados."""
import numpy as np
import escena as e
from gasolineras import cartel
C = e.h; VEN = 9                                                     # clase de las ventanas: van pegadas a la pared y no llevan caja de choque
COMARCAL = "1379802YL4417G"
# --- estacion de autobuses (2017): cubierta blanca en voladizo, nave negra con el nombre, pantallas grises y muros de gaviones
EST = np.array([(394.6, -876.3), (404.4, -866.8), (428.7, -891.6), (418., -901.)])
EU = (EST[3]-EST[0])/np.hypot(*(EST[3]-EST[0])); EV = np.array([EU[1], -EU[0]])      # a lo largo, hacia el sureste; y hacia la explanada
EC = EST.mean(0); EL, EA = float(np.hypot(*(EST[3]-EST[0]))), float(np.hypot(*(EST[1]-EST[0])))
MURO = (np.array([394., -906.]), np.array([413., -933.]))             # eje de la avenida por delante
def muro_corrido(M, a, b, grueso, alto, k, col, paso=4.):
    """Muro por trozos, cada uno a la altura de su suelo."""
    a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.hypot(*(b-a))/paso)); d = (b-a)/np.hypot(*(b-a)); P = [a+(b-a)*i/n for i in range(n+1)]
    for p, q in zip(P, P[1:]): z = [float(e.alt(x)) for x in (p, q)]; M.caja((p+q)/2, *d, float(np.hypot(*(q-p))), grueso, min(z)-1.5, max(z)+alto, k, col)
def estacion(M):
    import tiendas; u, v, c = EU, EV, EC; z = float(max(e.alt(EST))); p = lambda x, y: c+u*x+v*y; NEGRO, GRIS, BLANCO = C("24282B"), C("5E686C"), C("F2F2EF")
    M.caja(c, *u, EL, EA, z-1.2, z+.16, 3, C("B9B2A6"))               # anden
    M.caja(c, *u, EL, EA, z+4.7, z+5.35, 3, BLANCO); a = [np.append(p(x, y), z+4.69) for x, y in ((-EL/2, -EA/2), (-EL/2, EA/2), (EL/2, EA/2), (EL/2, -EA/2))]; M.tri([a[i] for i in ((0, 1, 2, 0, 2, 3) if np.cross(a[1]-a[0], a[2]-a[0])[2] < 0 else (0, 2, 1, 0, 3, 2))], 3, BLANCO)
    y = 2.8-EA/2; f = y+2.5; M.caja(p(0, y), *u, EL-6, 5., z-.5, z+3.6, 3, NEGRO)
    for x in np.arange(-9, 4.1, 2.6): M.caja(p(x, f), *u, 2.4, .1, z+.25, z+2.9, VEN, (.50, .58, .60))      # cristalera
    cartel(M, p(8.6, f+.06), -u if np.array([-u[1], u[0]])@v > 0 else u, z+1.5, 7., 7/8, tiendas.cual("ALCAÑIZ"))
    for x, l, h in ((EL/2-1.2, 4.2, 6.9), (1.6-EL/2, 1.6, 4.7)): M.caja(p(x, EA/2-3.4), *v, l, .55, z-.5, z+h, 3, GRIS)
    gav = (.50, .44, .36); muro_corrido(M, p(-EL/2, -EA/2-1.2), p(EL/2+1, -EA/2-1.2), .8, 4., 1, gav); muro_corrido(M, p(EL/2+1, -EA/2-1.2), (431.5, -937), .8, 3.6, 1, gav)
    d = (MURO[1]-MURO[0])/np.hypot(*(MURO[1]-MURO[0])); n = np.array([-d[1], d[0]]); q = lambda s: MURO[0]+d*s+n*7.8; muro_corrido(M, q(5), q(27), .3, 1.15, 3, C("A9A69F"), 5.5)
    s = 13.25; x = q(s)-n*.17; cartel(M, x, d, float(e.alt(q(s)))+.08, 7.4, 7.4/8, tiendas.cual("ESTACIÓN DE AUTOBUSES"))
# --- paredes con ventanas repetidas
def ventanas(M, a, b, z0, z1, planta, paso, ancho, alto, col, base=1.1, grupo=0):
    """Huecos oscuros con su marco claro, planta a planta. grupo: cuantas seguidas antes de dejar un pano ciego."""
    l = np.hypot(*(b-a)); d = (b-a)/max(l, 1e-6); f = np.array([d[1], -d[0]])*.05; k = int((l-.8)//paso)
    for i in range(k):
        if grupo and i % (grupo+1) == grupo: continue
        m = a+d*((l-k*paso)/2+(i+.5)*paso)
        for z in np.arange(z0+base, z1-alto-.2, planta):
            for w, h, g, c in ((ancho+.16, .08, 1., (.86, .85, .82)), (ancho, 0., 2., col)):
                p, q = m-d*w/2+f*g, m+d*w/2+f*g; A, B, D, E = [*p, z-h], [*q, z-h], [*q, z+alto+h], [*p, z+alto+h]; M.tri([A, B, D, A, D, E], VEN, c)
def comarcal(M):
    """Hospital comarcal: cuerpos del Catastro en hormigon color arena, ventanas corridas y rotulo turquesa."""
    import tiendas; from matplotlib.path import Path
    K = [(q[0], float(np.median(e.alt(q[0]))), e.alto(r, n, q[0].mean(0)), n) for r, _, n, q in e.B if r == COMARCAL]; z0 = float(np.median([k[1] for k in K])); R = [(Path(p), z0+H) for p, _, H, _ in K]; mejor = None
    V = np.vstack([v["q"] for v in e.VIAS if v["hw"] not in ("track", "service")]); arena = (.74, .64, .48)
    for p, _, H, n in K:
        p = p if e.area(p) > 0 else p[::-1]; z1 = z0+H
        M.tri([[[*p[i], z1] for i in t] for t in e.orejas(p)], 3, (.60, .57, .52))
        for a, b in zip(p, np.roll(p, -1, 0)):
            l = float(np.hypot(*(b-a)))
            if l < .15: continue
            d = (b-a)/l; f = np.array([d[1], -d[0]]); m = (a+b)/2+f*.6; h = max([z for P, z in R if P.contains_point(m)], default=None) if any(P.contains_point(m) for P, _ in R) else None
            if h is not None and h >= z1-.3: continue                 # pared interior
            za = min(z0, float(e.alt(a)), float(e.alt(b)))-1.5 if h is None else h-.1; s = l/3
            M.tri([[*a, za], [*b, za], [*b, z1+.5], [*a, za], [*b, z1+.5], [*a, z1+.5]], 3, arena)
            if l > 3.4 and n > 1: suelo = z0 if h is None else h; suelo = z0+round((suelo-z0)/3.05)*3.05; ventanas(M, a, b, suelo, z1, 3.05, 2.7, 2.1, 1.45, (.13, .16, .19), 1.)
            if h is None and l > 9 and not e.hay(m+f*4): r = float(np.hypot(*(V-m).T).min()); mejor = min(mejor or (1e9,), (r, tuple(a), tuple(b), z1), key=lambda t: t[0])
    r, a, b, z1 = mejor; a, b = np.array(a), np.array(b); d = (b-a)/np.hypot(*(b-a)); f = np.array([d[1], -d[0]]); m = (a+b)/2; w = min(10., np.hypot(*(b-a))-1)
    M.caja(m+f*1.7, *d, w+1, 3.4, z0+3.1, z0+3.1+w/8+.15, 3, (.88, .87, .84)); cartel(M, m+f*3.43, d, z0+3.18, w, w/8, tiendas.cual("HOSPITAL DE ALCAÑIZ"))      # marquesina de la entrada, en la pared mas cercana a una calle (supuesto)
    for s in (-1, 1): M.caja(m+f*2.9+d*s*(w/2-.3), *d, .6, .6, float(e.alt(m+f*2.9))-1, z0+3.1, 3, (.88, .87, .84))
def nuevo(M):
    """Hospital nuevo: paneles beis y ventanas oscuras agrupadas."""
    g = next(x["geometry"] for x in e.J("data/osm/reconocible.json") if x.get("tags", {}).get("name") == "Nuevo Hospital de Alcañiz" and x["tags"].get("building")); p = np.array([e.ll(q["lat"], q["lon"]) for q in g])[:-1]; p = p if e.area(p) > 0 else p[::-1]; z = float(e.alt(p.mean(0))); H = 4*3.6+.8
    M.tri([[[*p[i], z+H] for i in t] for t in e.orejas(p)], 3, (.70, .69, .66))
    for a, b in zip(p, np.roll(p, -1, 0)):
        l = float(np.hypot(*(b-a)))
        if l < .15: continue
        za = min(z, float(e.alt(a)), float(e.alt(b)))-2; M.tri([[*a, za], [*b, za], [*b, z+H], [*a, za], [*b, z+H], [*a, z+H]], 3, (.80, .73, .60)); ventanas(M, a, b, z, z+H, 3.6, 2.3, 1.75, 1.7, (.12, .16, .20), 1.05, 4)
