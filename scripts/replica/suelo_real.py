"""El suelo real de Alcañiz como malla: asfalto con su ancho, bordillo, acera, cesped, adoquin y pintura. -> salida/replica/suelo.bin y suelo.json
Cada material sale de un campo de distancias (negativo dentro) medido cada metro; los triangulos se cortan por la linea de cero.
La altura es la del terreno que sostiene las ruedas (cuadros de 4 m), con el mismo corte en diagonal: asi nunca se cruzan.
Visto en el juego el 2026-12-29: a la izquierda del eje de una loseta el cuadro se corta de suroeste a noreste; a la derecha, al reves.
Uso: python scripts/replica/suelo_real.py x y radio"""
import sys, json, struct, numpy as np, numba as nb
from scipy import ndimage as nd
sys.path[:0] = ["scripts/replica"]; import escena as e, gasolineras, servicios; from puentes import PUENTES
MAT = ["asfalto", "acera", "cesped", "adoquin", "enlucido", "rio"]; AS, AC, CE, AD, EN, RI = range(6)
BORDE_C = 1300.
NX, NY = e.LX, e.LY; ALZA, BORDE = .03, .11                                    # sobre el terreno, y alto del bordillo
@nb.njit(cache=True)
def tramos(D, Q, W, x0, y0, tope):
    """D = min(D, distancia al tramo - medio ancho)."""
    ny, nx = D.shape
    for i in range(len(Q)-1):
        ax, ay, bx, by = Q[i, 0]-x0, Q[i, 1]-y0, Q[i+1, 0]-x0, Q[i+1, 1]-y0; r = max(W[i], W[i+1])+tope; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy+1e-9
        for y in range(max(0, int(min(ay, by)-r)), min(ny, int(max(ay, by)+r)+2)):
            for x in range(max(0, int(min(ax, bx)-r)), min(nx, int(max(ax, bx)+r)+2)):
                t = ((x-ax)*dx+(y-ay)*dy)/L; t = 0. if t < 0 else 1. if t > 1 else t; d = np.hypot(x-ax-t*dx, y-ay-t*dy)-(W[i]+t*(W[i+1]-W[i]))
                if d < D[y, x]: D[y, x] = d
def accesos():
    """Extremos de los tableros: [(del final del tablero, 1 m adentro, al final del puente en OSM; medio ancho)]. El tablero acaba en el cruce, hasta 8 m antes que el puente de OSM, y ese trozo se quedaba de hierba (Ruben, 2026-12-31)."""
    o = []; M = {v["id"]: float(np.median(v["m"])) for v in e.VIAS if v["id"] in PUENTES}
    for v in json.load(open("salida/replica/red_ciudad.json", encoding="utf-8"))["vias"]:
        k = [j for j, a in enumerate(v["aire"]) if a]
        if not k: continue
        p = np.array(v["p"])[:, :2]
        for a, b in ((p[k[0]], p[k[0]+1]), (p[k[-1]+1], p[k[-1]])):
            u = (a-b)/np.hypot(*(a-b)); d, i, q = min(((float(np.hypot(*(q-a))), i, q) for i, t in PUENTES.items() for q in (t[0], t[-1])), key=lambda x: x[0])
            if d < 25 and (q-a)@u > .5 and e.rad(a) < BORDE_C: o.append((np.array([a-u, q]), M[i]))
    return o
def sin_asfalto(A):
    """Metros sin asfalto entre cada tablero y su calle, por el eje. Tiene que dar 0."""
    r = []
    for q, _ in accesos(): s = np.linspace(0, 1, 40)[:, None]; p = q[0]+(q[1]-q[0])*s-e.X0; r.append(float((nd.map_coordinates(np.asarray(A), [p[:, 1], p[:, 0]], order=1) > 0).mean()*np.hypot(*(q[1]-q[0]))))
    return r
def campos():
    g = lambda: np.full((NY+1, NX+1), 9., np.float32); A, S, P = g(), g(), g()
    for v in e.VIAS:
        if v["hw"] == "track" or len(v["q"]) < 2 or v["id"] in PUENTES: continue      # el tablero de un puente lo pone la carretera
        if v["hw"] == "pedestrian": tramos(P, v["q"], np.minimum(np.full(len(v["q"]), 3.), 3.), *e.X0, 4.); continue
        tramos(A, v["q"], v["m"], *e.X0, 4.)
        if v["hw"] != "service": tramos(S, v["q"], v["m"]+2.2, *e.X0, 4.)
    for q, m_ in accesos(): tramos(A, q, np.full(2, m_), *e.X0, 4.); tramos(S, q, np.full(2, m_+2.2), *e.X0, 4.)
    y, x = np.mgrid[0:NY+1, 0:NX+1].astype(np.float32)
    for cx, cy, g_, l, a in gasolineras.suelos()+servicios.suelos(): d_, n_ = gasolineras.dirs(g_); u, v = x+e.X0[0]-cx, y+e.X0[1]-cy; A = np.minimum(A, np.maximum(abs(u*d_[0]+v*d_[1])-l/2, abs(u*n_[0]+v*n_[1])-a/2)).astype(np.float32)      # explanada de cada gasolinera, taller, garaje y empresa
    import mobiliario                                                # franjas de aparcamiento
    for _, _, c_, _ in mobiliario.bahias(): tramos(A, c_, np.full(len(c_), mobiliario.FONDO/2+.1), *e.X0, 4.)
    hueco = (A > 0) & (nd.distance_transform_edt(A <= .9) > 2.1); print('medianas de menos de 1,8 m rellenas de asfalto:', int(hueco.sum()), 'm2'); A[hueco] = -.3      # entre dos calzadas pegadas no cabe bordillo: salia en zigzag
    m = lambda a, r: nd.map_coordinates(a, [y/r-.5, x/r-.5], order=1, mode="nearest", output=np.float32)
    dens = nd.zoom(nd.gaussian_filter(e.EDI[::8, ::8].astype(np.float32), 9), 8, order=1)      # parte construida en unos 35 m a la redonda: en las afueras solo se enlosa junto a las casas
    U = (.5-m(e._urb, .5))*6; S = np.minimum(S, np.where(m(dens, .5) < .17, np.maximum(U, m(e.DE, .5)-2.5), U)); verde = nd.gaussian_filter((e.F1[..., 1] > e.F1[..., 0]*1.02) & (e.F1.mean(2) < .55), 3., output=np.float32); G = (.5-m(verde, 1.))*8; K = g(); W = g()
    for ce, ra in e.anillos():
        d = np.hypot(x+e.X0[0]-ce[0], y+e.X0[1]-ce[1]); z = d < ra; tipo = next((t for q, t in e.CENTROS if np.hypot(*(q-ce)) < 12), None)
        G[z] = 9.
        if tipo == "fuente": K = np.minimum(K, d-6.8); W = np.minimum(W, d-5.5)
        elif tipo == "ladrillo": K = np.minimum(K, d-6.); W = W
        else: G = np.where(z, d-(ra-4.6), G)
        S = np.where(z, np.minimum(S, d-ra), S)
    from PIL import Image, ImageDraw
    im = Image.new("1", (NX, NY)); dr = ImageDraw.Draw(im)
    for z in e._g2(json.load(open("data/grande/osm/inv_zonas.json", encoding="utf-8"))):
        t = z.get("tags", {})
        if (t.get("leisure") in ("park", "garden") or t.get("landuse") in ("grass", "village_green")) and len(z.get("geometry") or []) > 3: dr.polygon([tuple(e.ll(g["lat"], g["lon"])-e.X0) for g in z["geometry"]], fill=1)
    parque = np.zeros((NY+1, NX+1), bool); parque[:NY, :NX] = np.array(im); lejos = m(e.DE, .5) > 5.; isla = np.zeros_like(parque)
    for ce, ra in e.anillos(): isla |= np.hypot(x+e.X0[0]-ce[0], y+e.X0[1]-ce[1]) < ra
    lum = e.F1.mean(2); claro = nd.gaussian_filter(nd.binary_opening((lum > .55) & (e.F1[..., 1] < e.F1[..., 0]*1.03), iterations=1).astype(np.float32), .8); cam = np.where(parque, (.45-m(claro, 1.))*4, 9.); P = np.minimum(P, cam); G = np.where(parque, np.minimum(G, np.maximum(-1., -cam)), G)
    S = np.where(parque, np.minimum(S, -1.), S)                      # un parque se hace entero: cesped, y tierra clara en los caminos
    G = np.where(parque | lejos | isla, G, np.maximum(G, .5))
    G = np.maximum(G, S-3.)                                          # el cesped del campo lo pone el terreno, no la malla
    F = np.stack([A, W, K, P, G, S]).astype(np.float32); r = e.rad(np.stack([x+e.X0[0], y+e.X0[1]], -1)).astype(np.float32); F[0] = np.maximum(F[0], r-BORDE_C-1.5); F[1:] = np.maximum(F[1:], r-BORDE_C)
    if max(sin_asfalto(F[0]), default=0) > .3: raise SystemExit(f'puentes: queda suelo sin asfaltar entre el tablero y la calle {sin_asfalto(F[0])}')
    return F      # la ciudad acaba en un circulo; fuera sigue scripts/red
@nb.njit(cache=True)
def corta(P, n, k, dentro, Q):
    """Deja en Q la parte del poligono con el campo k negativo (o positivo)."""
    m = 0; s = 1. if dentro else -1.
    for i in range(n):
        j = (i+1) % n; a, b = P[i, 3+k]*s, P[j, 3+k]*s
        if a <= 0:
            Q[m] = P[i]; m += 1
        if (a < 0 and b > 0) or (a > 0 and b < 0): Q[m] = P[i]+(P[j]-P[i])*(a/(a-b)); Q[m, 3+k] = 0.; m += 1
    return m
@nb.njit(cache=True)
def plano(a, b, c, d, u, w, rev):
    """Valor en un cuadro (a suroeste, b sureste, c noreste, d noroeste) cortado en dos triangulos; rev: corte de sureste a noroeste."""
    if rev: return a+u*(b-a)+w*(d-a) if u+w <= 1 else c+(1-u)*(d-c)+(1-w)*(b-c)
    return a+u*(b-a)+w*(c-b) if u >= w else a+w*(d-a)+u*(c-d)
@nb.njit(cache=True)
def basta(F, y, x, p, tol, rev):
    """Vale un cuadro de p metros sin partir: cada borde que se ve dentro es casi recto."""
    if p == 1: return True
    for k in range(F.shape[0]):
        a, b, c, d = F[k, y, x], F[k, y, x+p], F[k, y+p, x+p], F[k, y+p, x]; lo = 1e9; hi = -1e9; err = 0.
        for v in range(p+1):
            for u in range(p+1):
                f = F[k, y+v, x+u]; lo = min(lo, f); hi = max(hi, f); U, W = u/p, v/p; g = plano(a, b, c, d, U, W, rev); err = max(err, abs(f-g))
        if hi < 0: return True                                      # todo de este material: lo que mande menos no se ve
        if lo < 0 and err > tol: return False
    return True
@nb.njit(cache=True)
def loseta(F, Z, cx, cy, n):
    """Triangulos (material, 3 puntos) y bordes (material de arriba, 2 puntos) de n x n cuadros de 4 m."""
    T = np.empty((90000, 10)); B = np.empty((30000, 7)); nt = nb_ = 0; nk = F.shape[0]; V = np.empty((3, 3+nk)); R = np.empty((24, 3+nk)); I = np.empty((24, 3+nk))
    for j in range(cy, cy+n):
        for i in range(cx, cx+n):
            z = (Z[j, i], Z[j, i+1], Z[j+1, i+1], Z[j+1, i]); C = F[:, j*4:j*4+5, i*4:i*4+5]
            if C[0].min() >= 0 and C[nk-1].min() >= 0 and C[3].min() >= 0: continue
            L = [(0, 0, 4)]; rev = (i//9) % 2 == 1                  # losetas de 18 cuadros: los 9 de la derecha
            while len(L):
                a, b, p = L.pop()
                if not basta(C, b, a, p, .05 if p > 2 else .08, rev):
                    p //= 2
                    for db in (0, p):
                        for da in (0, p): L.append((a+da, b+db, p))
                    continue
                for _ in range(1):
                    for h in range(2):
                        if rev: E = ((0, 0), (p, 0), (0, p)) if h == 0 else ((p, 0), (p, p), (0, p))
                        else: E = ((0, 0), (p, 0), (p, p)) if h == 0 else ((0, 0), (p, p), (0, p))
                        for q in range(3):
                            u, v = a+E[q][0], b+E[q][1]; U, W = u/4., v/4.
                            V[q, 0] = i*4+u; V[q, 1] = j*4+v; V[q, 2] = plano(z[0], z[1], z[2], z[3], U, W, rev)
                            for k in range(nk): V[q, 3+k] = C[k, v, u]
                        m = 3; R[:3] = V
                        for k in range(nk):                         # por orden de mando: lo que cae dentro del campo k es del material k; el resto sigue
                            w = corta(R, m, k, True, I)
                            for t in range(1, w-1):
                                T[nt, 0] = k
                                for q, s in enumerate((0, t, t+1)): T[nt, 1+3*q:4+3*q] = I[s, :3]
                                nt += 1
                            r = corta(R, m, k, False, I); m = r
                            if m < 3: break
                            R[:m] = I[:m]
                            if k == 0:                              # borde del asfalto: bordillo, si lo de al lado es de la malla
                                for q in range(m):
                                    s = (q+1) % m
                                    if R[q, 3] == 0. and R[s, 3] == 0. and (R[q, 2+nk] < 0 or R[s, 2+nk] < 0 or R[q, 6] < 0): B[nb_, 0] = 0; B[nb_, 1:4] = R[q, :3]; B[nb_, 4:7] = R[s, :3]; nb_ += 1
    return T[:nt], B[:nb_]
def rayas():
    """Pintura: ejes, bordes, pasos, stops y cedas. Cuadrilateros en planta."""
    o = []; r = lambda a, b, w: o.append([a+(q := np.array([-(b-a)[1], (b-a)[0]])/max(1e-6, np.hypot(*(b-a)))*w/2), a-q, b-q, b+q]); C = np.array([q for q, _ in e.NOD]); cuenta = dict(crossing=0, stop=0, give_way=0)
    # calzadas punteadas cada metro: un borde que cae dentro de otra (entrada y salida de una rotonda al juntarse) no se pinta, o salen rayas cruzadas
    P_, W_, I_ = [], [], []
    for i, v in enumerate(e.VIAS):
        if v["hw"] in ("track", "pedestrian", "service") or len(v["q"]) < 2: continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(v["q"], axis=0).T))]; f = np.arange(0, s[-1], 1.); P_.append(np.c_[np.interp(f, s, v["q"][:, 0]), np.interp(f, s, v["q"][:, 1])]); W_.append(np.interp(f, s, v["m"])); I_.append(np.full(len(f), i))
    from scipy.spatial import cKDTree; P_, W_, I_ = np.vstack(P_), np.concatenate(W_), np.concatenate(I_); T_ = cKDTree(P_)
    def ajena(p, i): k = np.array(T_.query_ball_point(p, 7.), int); return len(k) > 0 and bool(((I_[k] != i) & (np.hypot(*(P_[k]-p).T) < W_[k]-.7)).any())
    for i_, v in enumerate(e.VIAS):
        if v["hw"] not in ("trunk", "secondary", "tertiary", "trunk_link") or v["rot"] or v["id"] in PUENTES: continue
        q, nn, w = v["q"], v["nn"], v["m"]
        for k in range(len(q)-1):
            if np.hypot(*(C-q[k]).T).min() < 5: continue
            if w[k] > 2.7 and not v["un"] and k % 4 < 2: r(q[k], q[k+1], .13)
            if v["ref"] and w[k] > 2.5: [r(a, b, .13) for s in (1, -1) if e.rad(q[k]) < 1330 for a, b in [(q[k]+nn[k]*s*(w[k]-.35), q[k+1]+nn[k+1]*s*(w[k+1]-.35))] if not (ajena(a, i_) or ajena(b, i_) or ajena((a+b)/2, i_))]
    import mobiliario; V = [v for v in e.VIAS if v["hw"] not in ("pedestrian", "track")]
    for p, t in e.NOD:
        d, i = min((np.hypot(*(v["q"]-p).T).min(), i) for i, v in enumerate(V))
        if d > 6: continue
        v = V[i]; k = int(np.hypot(*(v["q"]-p).T).argmin()); g, nn, w, m = v["g"][k], v["nn"][k], v["m"][k], v["q"][k]; nn = nn if mobiliario.sentido(p, g, v["un"], t)@g > 0 else -nn; cuenta[t["highway"]] += 1
        if t["highway"] == "crossing": [r(m+nn*(u+.25)-g*2, m+nn*(u+.25)+g*2, .5) for u in np.arange(-w+.25, w-.4, 1.)]
        elif t["highway"] == "stop": r(m-nn*w, m, .45)
        else: [r(m+nn*u, m+nn*(u+.45), .4) for u in np.arange(-w+.2, 0, .8)]
    o = np.array(o); return o[e.rad(o.mean(1)) < BORDE_C-1], cuenta
def rio(Z):
    """Lamina de agua del Guadalope: cuadros de 6 m de largo, de orilla a orilla, con la pendiente real y siempre bajando."""
    sys.path[:0] = ["scripts/datos", "scripts/red"]; import rio as RIO, ciudad as CI
    G = RIO.rio(json.load(open("data/red.json", encoding="utf-8"))); G = G[CI.rad(G) < BORDE_C-3]-(CI.CIU["x"], CI.CIU["z"]); q = np.column_stack([CI._C*G[:, 0]+CI._S*G[:, 1], CI._S*G[:, 0]-CI._C*G[:, 1]])
    h = nd.gaussian_filter1d(np.minimum.accumulate(altura(Z, q)), 2)+.18; u = np.gradient(q, axis=0); u /= np.hypot(*u.T)[:, None]; n = np.column_stack([-u[:, 1], u[:, 0]]); W = []
    for s in (1, -1):
        d = np.arange(2, 25, 1.); a = altura(Z, (q[:, None]+n[:, None]*s*d[None, :, None]).reshape(-1, 2)).reshape(len(q), -1) > h[:, None]; w = np.where(a.any(1), d[a.argmax(1)], 24.); W.append(nd.gaussian_filter1d(w, 2)+1.5)      # hasta donde la orilla sobresale
    A = np.column_stack([q+n*W[0][:, None], h]); B = np.column_stack([q-n*W[1][:, None], h]); ok = np.hypot(*np.diff(q, axis=0).T) < 12
    return np.stack([A[:-1], B[:-1], B[1:], A[1:]], 1)[ok], W
def altura(Z, p):
    """Altura de la malla (dos triangulos por cuadro), no la del modelo del IGN."""
    q = (np.asarray(p)-e.X0)/4; i, j = np.floor(q).astype(int).T; u, w = (q-np.floor(q)).T; a, b, c, d = Z[j, i], Z[j, i+1], Z[j+1, i+1], Z[j+1, i]; return np.where((i//9) % 2 == 1, np.where(u+w <= 1, a+u*(b-a)+w*(d-a), c+(1-u)*(d-c)+(1-w)*(b-c)), np.where(u >= w, a+u*(b-a)+w*(c-b), a+w*(d-a)+u*(c-d)))
def pieza(T, B, Q, Z, o, RR=()):
    """Vertices del juego: posicion, normal, uv y color."""
    P = []; add = lambda m, X, uv, n, c: P.append((m, X, uv, n, c)); UV = lambda X, k: X[..., :2]/k
    est = {0: (AS, .0, 8., (1, 1, 1)), 1: (EN, .02, 2., (.10, .19, .20)), 2: (EN, .30, 1., (.55, .25, .18)), 3: (AD, BORDE, 3., (1, 1, 1)), 4: (CE, BORDE, 5., (1, 1, 1)), 5: (AC, BORDE, 2.4, (1, 1, 1))}
    for k, (m, h, s, c) in est.items():
        X = T[T[:, 0] == k][:, 1:].reshape(-1, 3, 3).copy()
        if len(X): X[..., 2] += h+ALZA; X[..., :2] += e.X0; n = np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]); g = np.linalg.norm(n, axis=1) > 1e-5; X, n = X[g], n[g]; add(m, X, UV(X, s), n/np.linalg.norm(n, axis=1)[:, None], c)
    if len(B):
        a, b = B[:, 1:4].copy(), B[:, 4:7].copy(); a[:, :2] += e.X0; b[:, :2] += e.X0; g = np.hypot(*(b-a)[:, :2].T) > .01; a, b = a[g], b[g]; d = (b-a)[:, :2]; d /= np.hypot(*d.T)[:, None]; up = np.array([0, 0, 1.]); f = np.column_stack([d[:, 1], -d[:, 0], np.zeros(len(d))])
        for p, q, h0, h1, fn, cl in ((a, b, ALZA-.05, ALZA+BORDE+.005, f, (.80, .79, .75)),):       # cara del bordillo y su tapa de 15 cm
            A0, B0, A1, B1 = p+up*h0, q+up*h0, p+up*h1, q+up*h1; X = np.concatenate([np.stack([A0, B0, B1], 1), np.stack([A0, B1, A1], 1)]); add(EN, X, np.stack([X[..., 0]+X[..., 1], X[..., 2]], -1)/2, np.concatenate([fn, fn]), cl)
            A2, B2 = A1-fn*.15, B1-fn*.15; X = np.concatenate([np.stack([A1, B1, B2], 1), np.stack([A1, B2, A2], 1)]); add(EN, X, UV(X, 2.), np.tile(up, (len(X), 1)), cl)
    if len(Q):
        X = np.dstack([Q, altura(Z, Q.reshape(-1, 2)).reshape(-1, 4)+ALZA+.02]); X = np.concatenate([X[:, [0, 1, 2]], X[:, [0, 2, 3]]]); n = np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]); X[n[:, 2] < 0] = X[n[:, 2] < 0][:, ::-1]; add(EN, X, UV(X, 2.), np.tile([0, 0, 1.], (len(X), 1)), (1.05, 1.05, 1.03))
    if len(RR):
        X = np.concatenate([RR[:, [0, 1, 2]], RR[:, [0, 2, 3]]]); n = np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]); X[n[:, 2] < 0] = X[n[:, 2] < 0][:, ::-1]; add(RI, X, UV(X, 9.), np.tile([0, 0, 1.], (len(X), 1)), (1, 1, 1))
    b, n_, t = b"", 0, 0
    for m, X, uv, n, c in P:
        if not len(X): continue
        uv = uv-np.floor(uv.reshape(-1, 2).min(0)); llano = abs(n[:, 2]) > .8                      # en llano, la normal del terreno: se comparten vertices y no se ven los triangulos
        for i in range(0, len(X), 21000):
            x = X[i:i+21000].reshape(-1, 3); N_ = np.repeat(n[i:i+21000], 3, 0); l = np.repeat(llano[i:i+21000], 3); N_[l] = normal(x[l, :2]); x = x-o
            V, I = np.unique(np.column_stack([x[:, 0], x[:, 2], -x[:, 1], N_[:, 0], N_[:, 2], -N_[:, 1], uv[i:i+21000].reshape(-1, 2)*(1, -1)]).astype("<f4").round(3), axis=0, return_inverse=True); I = I.reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
            if not len(I): continue
            b += struct.pack("<3i", m, len(V), len(I))+V.astype("<f4").tobytes()+np.tile(np.append(np.clip(np.array(c)*128, 0, 255), 255), (len(V), 1)).astype(np.uint8).tobytes()+I.astype("<u2").tobytes(); n_ += 1; t += len(I)
    return struct.pack("<i", n_)+b, t
def normal(p):
    """Normal suave del terreno, de una rejilla de 4 m."""
    q = ((np.asarray(p)-e.X0)/4).T[::-1]; gy, gx = GR; a = np.column_stack([-nd.map_coordinates(gx, q, order=1, mode="nearest"), -nd.map_coordinates(gy, q, order=1, mode="nearest"), np.ones(q.shape[1])]); return a/np.linalg.norm(a, axis=1)[:, None]
def una(a):
    """Una loseta de 128 m de la malla (en su propio proceso)."""
    j, i, rr, qq = a; F, Z = _D; c = e.X0+(np.array([i, j])+.5)*128; T, B = loseta(F, Z, i*32, j*32, 32)
    if not len(T) and not len(rr): return None
    assert len(T) < 89000 and len(B) < 29000; o = np.array([*c, float(Z[j*32+16, i*32+16])]); b, t = pieza(T, B, qq, Z, o, rr); nom = f"als_{i:02d}{j:02d}"
    return struct.pack("<i", len(nom))+nom.encode()+struct.pack("<i", 1)+b, dict(t=nom, x=float(o[0]), y=float(o[2]), z=float(-o[1]), r=95., tri=t)
def _ini(): global _D, GR; _D = np.load("salida/replica/campos.npy", mmap_mode="r"), np.load("salida/replica/alturas.npy"); _D = np.ascontiguousarray(_D[0]), _D[1]; GR = np.gradient(_D[1], 4.)
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    x, y, R = map(float, sys.argv[1:4]); F = campos(); Z = e.alt(np.dstack(np.meshgrid(np.arange(0, NX+1, 4.)+e.X0[0], np.arange(0, NY+1, 4.)+e.X0[1]))); np.save("salida/replica/alturas.npy", Z); np.save("salida/replica/campos.npy", F); GR = np.gradient(Z, 4.)
    # losetas de terreno de 72 x 64 m para sostener las ruedas, dentro del radio de la ciudad
    G = [(j, i) for j in range(0, len(Z)-16, 16) for i in range(9, Z.shape[1]-9, 18) if (min(e.rad(e.X0+(i*4+a, j*4+32+b)) for a in (-36, 0, 36) for b in (-32, 0, 32)) < 1304)]; open("salida/replica/terreno.bin", "wb").write(struct.pack("<3i2f", len(G), *Z.shape, *e.X0)+Z.astype("<f4").tobytes()+np.array(G, "<i4").tobytes())
    RR, wr = rio(Z); cr = np.floor((RR[:, :, :2].mean(1)-e.X0)/128).astype(int); print("rio:", len(RR), "cuadros; ancho", np.percentile(wr[0]+wr[1], [5, 50, 95]).round(1), "m"); Q, cuenta = rayas(); cq = np.floor((Q.mean(1)-e.X0)/128).astype(int); out, col = [], []
    A = [(j, i, RR[(cr == (i, j)).all(1)], Q[(cq == (i, j)).all(1)]) for j in range(NY//128) for i in range(NX//128) if min(e.rad(e.X0+(np.array([i, j])+(a, b))*128) for a in (0, .5, 1) for b in (0, .5, 1)) < 1304]
    with ProcessPoolExecutor(int(__import__("os").environ.get("BA11_PROCESOS", 5)), initializer=_ini) as p: out, col = zip(*[r for r in p.map(una, A, chunksize=4) if r])
    open("salida/replica/suelo.bin", "wb").write(struct.pack("<i", len(MAT))+b"".join(struct.pack("<i", len(m))+m.encode() for m in MAT)+struct.pack("<i", len(out))+b"".join(out)); json.dump(col, open("salida/replica/suelo.json", "w"), indent=0)
    print(len(out), "losetas;", sum(c["tri"] for c in col), "triangulos; la mayor", max(c["tri"] for c in col), ";", len(Q), "rayas", cuenta, "; MB", round(sum(map(len, out))/1e6))
