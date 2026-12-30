"""Las gasolineras de Alcañiz (Rubén, 2026-12-30: tres en la avenida Zaragoza y ninguna en la avenida Aragon; la cuarta, en la avenida Maestrazgo).
Planta de las marquesinas: Catastro y ortofoto PNOA (CC BY 4.0 scne.es); la del numero 75, a ojo mirando el mapa. Altos y surtidores, estimados."""
import json, numpy as np
import escena as e                                                  # tiendas se carga al usarla: escena todavia se esta leyendo cuando pregunta por sobra()
C = e.h; BLANCO, GRIS, HORMIGON, NEGRO = C("ECECEA"), C("8E9296"), C("B9B6AE"), C("24272A")
# techos: centro, angulo del lado largo, largo, ancho, alto libre. islas: a lo largo y a lo ancho del primer techo. totem: sitio y angulo
G = {
 "alc_gas75": dict(rot="bonÀrea", faja=C("C9252B"), techos=[(-1349.5, 186, -66, 30, 9.5, 5.)], islas=[(-9, 0), (0, 0), (9, 0)], totem=(-1356.5, 203, 8), casas=[(-1334.5, 163, -66, 16, 8.5, 3.6), (-1366, 161, -84, 20, 16, 6.)], suelo=[(-1346, 180, -66, 62, 25)]),
 "alc_gas100": dict(rot="REPSOL", faja=C("F28C00"), techos=[(-1722.5, 200, 16, 25, 16, 5.3), (-1713.5, 212.5, 16, 22, 12, 5.3)], islas=[(-6.5, -3.6), (5, -3.6), (-6.5, 3.6), (5, 3.6)], totem=(-1695, 193, 105), casas=[(-1718, 221.5, 16, 15, 5.5, 3.4)], suelo=[(-1719, 206, 16, 46, 46)]),
 "alc_gashiper": dict(rot="Gasolinera Alcampo", faja=C("D8232A"), techos=[(-2044, 42, 15, 19.5, 6.5, 5.)], islas=[(-5, 0), (5, 0)], totem=(-2050, 62, 105), casas=[], suelo=[(-2042, 46, 15, 34, 34)]),
 "alc_gasmaes": dict(rot="MOEVE", faja=C("12356B"), techos=[(222, -697, -53.3, 24, 9, 5.)], islas=[(-6, 0), (6, 0)], totem=(212, -681, 37), casas=[], suelo=[(224, -696, -53.3, 36, 17)])}
APARCA = [(-2031.7, 21.7, -75, 27, 9, 2.6), (-2015.4, 22.7, -75, 21.5, 9, 2.6)]                       # techos con placas solares del aparcamiento del hipermercado
dirs = lambda g: (lambda a: (np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])))(np.radians(g))
def dentro(p, r, m=0.):
    x, y, g, l, a = r[:5]; d, n = dirs(g); v = np.asarray(p, float)-(x, y); return (abs(v@d) < l/2+m) & (abs(v@n) < a/2+m)
def sobra(r, c):
    """Cuerpos del Catastro que no son casas: marquesinas (las pone este archivo) y la nave derribada del numero 75."""
    return r.startswith("9686415") or any(dentro(c, t, .5) for g in G.values() for t in g["techos"]) or any(dentro(c, t, .5) for t in APARCA)
def losa(M, r, z, g, faja):
    """Techo plano con su canto de color; por debajo, blanco."""
    x, y, a, l, w = r[:5]; d, n = dirs(a); c = np.array([x, y]); M.caja(c, *d, l, w, z, z+g, 3, faja); P = [np.append(c+d*i*l/2+n*j*w/2, z) for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))]; M.tri([P[0], P[1], P[2], P[0], P[2], P[3]], 3, BLANCO)
def columnas(r, k, m=1.6): x, y, a, l, w = r[:5]; d, n = dirs(a); f = [0] if w < 11 else [-w/2+m, w/2-m]; return [np.array([x, y])+d*u+n*v for u in np.linspace(-l/2+m, l/2-m, k) for v in f]
def cartel(M, c, d, z, w, h, i):
    """Rotulo de pie sobre la recta c + d, visto desde su derecha."""
    import tiendas; n = np.array([d[1], -d[0]]); a, b = c-d*w/2, c+d*w/2; P = [np.append(a, z), np.append(b, z), np.append(b, z+h), np.append(a, z+h)]; u = tiendas.uv4(i); M.tri([P[0], P[1], P[2], P[0], P[2], P[3]], 7, (1, 1, 1), [u[0], u[1], u[2], u[0], u[2], u[3]], n=np.broadcast_to(np.append(n, 0.), (2, 3, 3)))
def islas(g):
    x, y, a = g["techos"][0][:3]; d, n = dirs(a); return [np.array([x, y])+d*u+n*v for u, v in g["islas"]]
def hacer(nom):
    import tiendas; g = G[nom]; i = tiendas.cual(g["rot"])
    def f(M):
        for r in g["techos"]:
            x, y, a, l, w, h = r; d, n = dirs(a); z = float(e.alt(np.array([x, y])))+h; losa(M, r, z, 1., g["faja"]); [M.caja(c, *d, .4, .4, float(e.alt(c))-1, z, 3, BLANCO) for c in columnas(r, max(2, round(l/9)))]
            for s in (1, -1): cartel(M, np.array([x, y])+n*s*(-w/2-.04), d*s, z+.12, 6.1, .76, i)
            for s in (1, -1): cartel(M, np.array([x, y])+d*s*(l/2+.04), n*s, z+.12, min(6.1, w-1), min(6.1, w-1)/8, i)
        d, n = dirs(g["techos"][0][2])
        for c in islas(g):
            z = float(e.alt(c)); M.caja(c, *d, 4.2, 1.2, z-.3, z+.17, 3, HORMIGON)
            for u in (-.95, .95):
                p = c+d*u; M.caja(p, *d, .95, .5, z+.17, z+1.25, 3, BLANCO); M.caja(p, *d, .95, .52, z+1.25, z+1.62, 3, NEGRO); M.caja(p, *d, .95, .5, z+1.62, z+1.95, 3, g["faja"])
                for s in (1, -1): M.caja(p+n*s*.28+d*.2, *d, .08, .1, z+.7, z+1.3, 3, NEGRO)              # mangueras
            [M.caja(c+d*u, *d, .12, .9, z+.17, z+.75, 3, C("E2B93B")) for u in (-2., 2.)]
        *p, a = g["totem"]; p = np.array(p); d, n = dirs(a); z = float(e.alt(p)); M.caja(p, *d, 1.7, .35, z-1, z+1.6, 3, GRIS); M.caja(p, *d, 2.4, .4, z+1.6, z+6., 3, g["faja"])
        for s in (1, -1): cartel(M, p-n*s*.23, d*s, z+5.2, 2.3, 2.3/6, i); [cartel(M, p-n*s*.23, d*s, z+4.4-.7*k, 2.1, 2.1/6, tiendas.cual("95  ·  DIÉSEL")) for k in range(1)]
        for x, y, a, l, w, h in g["casas"]:
            c = np.array([x, y]); d, n = dirs(a); z = float(e.alt(c)); M.caja(c, *d, l, w, z-1, z+h, 3, BLANCO); M.caja(c, *d, l+.12, w+.12, z+h-.5, z+h+.1, 3, g["faja"])
            if h < 4: M.caja(c, *d, l-1.2, w+.08, z+.5, z+2.5, 3, C("2C3A44"))                          # cristalera de la tienda
        if nom == "alc_gashiper":
            for r in APARCA: x, y, a, l, w, h = r; d, n = dirs(a); z = float(e.alt(np.array([x, y])))+h; losa(M, r, z, .18, C("1B2740")); [M.caja(c, *d, .18, .18, float(e.alt(c))-1, z, 3, GRIS) for c in columnas(r, 6)]
    return f
def suelos():
    """Rectangulos asfaltados de cada estacion."""
    return [r for g in G.values() for r in g["suelo"]]
def puntos(R):
    """Donde se reposta: un punto a cada lado de la isla (con uno solo en el centro habia que parar muy justo, visto en el juego) y el cruce de la ciudad mas cercano, del que depende el punto en el juego."""
    Z = np.array([z["centro"][:2] for z in R["piezas"]]); o = []
    for nom, g in G.items():
        d, n = dirs(g["techos"][0][2]); g_ = islas(g); k = int(np.hypot(*(Z-np.mean(g_, 0)).T).argmin())
        for c in (c+n*s*1.1 for c in g_ for s in (1, -1)): o.append(dict(gasolinera=nom, pieza=R["piezas"][k]["t"], p=[round(float(v), 3) for v in (*c, e.alt(c))], d=[round(float(v), 5) for v in d], lejos=round(float(np.hypot(*(Z[k]-c))), 1)))
    return o
if __name__ == "__main__":
    o = puntos(json.load(open("salida/replica/red_ciudad.json", encoding="utf-8"))); json.dump(o, open("salida/replica/gasolineras.json", "w"), indent=0); print(len(o), "puntos de repostaje:", [(x["gasolinera"], x["pieza"], x["lejos"]) for x in o])
