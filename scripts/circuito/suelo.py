"""Suelo de MotorLand: pista, calle de boxes, gravas, pintura, pianos, parrilla y aparcamientos. -> salida/circuito/suelo.bin, suelo.json, terreno.bin, campos.npy
Usa los mismos cortes de malla que la ciudad (scripts/replica/suelo_real.py), con otros materiales. Uso: python scripts/circuito/suelo.py"""
import json, os, struct, sys
os.environ["NUMBA_CACHE_DIR"] = "salida/circuito/numba"                    # la cache de la ciudad se compila en otros procesos y aqui no se puede leer
import numpy as np
sys.path[:0] = ["scripts/circuito", "scripts/replica"]; import base as b
import suelo_real as S, types
from scipy import ndimage as nd
from scipy.spatial import cKDTree
S.e = types.SimpleNamespace(X0=b.X0)                                  # los cortes, la altura y las normales, sobre este recuadro
PISTA, FIRME, PINTA, GRAVA, CESPED, RESTO = range(6)
EST = {PISTA: (S.AS, .0, 8., (.80, .80, .84)), FIRME: (S.AS, .0, 8., (1.35, 1.32, 1.26)), PINTA: (S.EN, .01, 2., (.03, .17, .10)), GRAVA: (S.EN, .0, 2.5, (.30, .25, .19)), CESPED: (S.CE, .02, 5., (.66, .68, .58)), RESTO: (S.EN, .0, 2.5, (.22, .18, .135))}
def orto():
    """Ortofoto a 0,5 m, remuestreada a la rejilla de 1 m del recuadro."""
    from PIL import Image
    im = np.asarray(Image.open("data/grande/pnoa/oeste_50cm.jpg")); g = np.dstack(np.meshgrid(np.arange(b.NX+1.), np.arange(b.NY+1.)))+b.X0; u = b.a_utm(g.reshape(-1, 2)); ij = [np.clip(4000-(u[:, 1]-4550300)*2, 0, im.shape[0]-1).astype(int), np.clip((u[:, 0]-733900)*2, 0, im.shape[1]-1).astype(int)]; return im[ij[0], ij[1]].reshape(*g.shape[:2], 3).astype(np.float32)
def foto(p, _i=[]):
    if not _i: from PIL import Image; _i.append(np.asarray(Image.open("data/grande/pnoa/oeste_50cm.jpg")))
    u = b.a_utm(p); return _i[0][np.clip(4000-(u[..., 1]-4550300)*2, 0, 7999).astype(int), np.clip((u[..., 0]-733900)*2, 0, 7999).astype(int)].astype(np.float32)
def campos(O):
    from PIL import Image, ImageDraw
    F = np.full((6, b.NY+1, b.NX+1), 9., np.float32); W = lambda q, w: np.full(len(q), float(w))
    def zona(L, menos=0.):
        im = Image.new("1", ((b.NX+1)*2, (b.NY+1)*2)); D = ImageDraw.Draw(im)
        for P in L: D.polygon([tuple((q-b.X0)*2) for q in P], fill=1)
        m = np.array(im); d = (nd.distance_transform_edt(~m)-nd.distance_transform_edt(m))/2; return np.clip(d[::2, ::2]+menos, -9, 9).astype(np.float32)
    c = np.vstack([b.PISTA, b.PISTA[:1]]); S.tramos(F[PISTA], c, W(c, b.J["ancho"]/2), *b.X0, 4.)
    for no, q, w in b.OTRAS:
        if "Pit" not in no: S.tramos(F[PISTA], q, W(q, w), *b.X0, 4.)
    F[FIRME] = zona(b.APARCA)
    for no, q, w in b.OTRAS:                                          # la calle de boxes es de hormigon claro y llega hasta el edificio
        if "Pit" in no: S.tramos(F[FIRME], q, W(q, w+5.), *b.X0, 4.)
    for i, q, w, _ in b.VIALES:
        if i not in b.TIERRA: S.tramos(F[FIRME], q, W(q, w), *b.X0, 4.)
    F[GRAVA] = zona(b.GRAVA)
    for i, q, w, _ in b.VIALES:
        if i in b.TIERRA: S.tramos(F[GRAVA], q, W(q, w), *b.X0, 4.)      # los caminos de La Estanca son de tierra
    F[CESPED] = zona(b.CESPED)
    v = (O[..., 1] > O[..., 0]+22) & (O[..., 2] > O[..., 0]+2) & (F[PISTA] < 9) | (O[..., 1] > O[..., 0]+30) & (O[..., 2] > O[..., 0]+8)      # verde azulado de la pintura; el cesped no lo es
    v &= nd.distance_transform_edt(F[PISTA] > 0) < 26; l, n = nd.label(nd.binary_opening(nd.binary_closing(v, iterations=2), iterations=1)); g = nd.sum(l > 0, l, range(n+1)); v = np.r_[False, g[1:] > 60][l]
    F[PINTA] = np.clip(nd.gaussian_filter(nd.distance_transform_edt(~v)-nd.distance_transform_edt(v), .8), -9, 9); print("pintura verde medida en la foto:", int(v.sum()), "m2")
    F[RESTO] = np.minimum(F[:5].min(0), F[PISTA]-3.); return F       # tres metros de tierra batida a cada lado de la pista
def pintura():
    """Cuadrilateros en planta y su color: lineas del borde, pianos, parrilla, meta, calle de boxes y plazas."""
    o = []; BL, NA, AZ = (.93, .92, .90), (.46, .09, .03), (.10, .20, .45)
    def r(a, c, w, col=BL):
        d = c-a; l = np.hypot(*d)
        if l > .05: q = np.array([-d[1], d[0]])/l*w/2; o.append(([a+q, a-q, c-q, c+q], col))
    Q, N, M = b.PISTA, b.normal(b.PISTA, True), b.J["ancho"]/2; n = len(Q); ot = np.vstack([q for _, q, _ in b.OTRAS]); ow = np.concatenate([np.full(len(q), w) for _, q, w in b.OTRAS]); to = cKDTree(ot); pn = {}
    libre = lambda p: (lambda d, k: d > ow[k]-.4)(*to.query(p))      # donde se junta otra pista no hay borde
    t = np.roll(Q, -3, 0)-np.roll(Q, 3, 0); g = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); cu = nd.maximum_filter1d((np.abs(np.angle(np.exp(1j*(np.roll(g, -3)-np.roll(g, 3)))))/(6*b.PASO) > 1/260).astype(np.uint8), 9, mode="wrap") > 0
    for s in (-1, 1):
        L = np.median([foto(Q+N*s*(M+x)) for x in (-.5, 0., .5, 1., 1.5)], 0); k = (L[:, 0] > L[:, 1]*1.2) & (L[:, 0] > 110); k = nd.binary_opening(nd.binary_closing(k, iterations=4), iterations=3); pn[s] = k      # banda naranja de la foto
        for i in range(n):
            j = (i+1) % n
            if not (libre(Q[i]+N[i]*s*M) and libre(Q[j]+N[j]*s*M)): continue
            r(Q[i]+N[i]*s*(M-.22), Q[j]+N[j]*s*(M-.22), .14)
            if k[i]: a, c = Q[i]+N[i]*s*(M+.65), Q[j]+N[j]*s*(M+.65); m = (a+c)/2; r(a, m, 1.3, NA); r(m, c, 1.3, BL if cu[i] else NA)          # a franjas en las curvas
    print("pianos medidos en la foto:", [round(float(v.mean()*100)) for v in pn.values()], "% de cada lado")
    # meta, bajo el puente; la parrilla queda detras, en filas de 8 m alternadas
    g = np.array(b.J["meta_real"])+b.T; i = int(np.hypot(*(Q-g).T).argmin()); d = -np.array([N[i][1], -N[i][0]]); r(Q[i]-N[i]*(M-.3), Q[i]+N[i]*(M-.3), .5)
    for f in range(40):
        j = (i-2-int(round((f*8+8)/b.PASO))) % n; t = np.array([-N[j][1], N[j][0]]); l = -1 if f % 2 else 1; p = Q[j]+N[j]*l*3.1; r(p-N[j]*1.3, p+N[j]*1.3, .18); [r(p+N[j]*s*1.3, p+N[j]*s*1.3-t*1.1, .15) for s in (-1, 1)]
    for no, q, w in b.OTRAS:
        m = b.normal(q, False); t_ = cKDTree(Q); ok = t_.query(q)[0] > M+.6
        for s in (-1, 1): [r(q[k]+m[k]*s*(w-.22), q[k+1]+m[k+1]*s*(w-.22), .12) for k in range(len(q)-1) if ok[k] and ok[k+1] and t_.query(q[k]+m[k]*s*w)[0] > M]
    for P in b.PLAZAS: [r(P[k], P[k+1], .10) for k in range(len(P)-1)]
    for _, q, w, t in b.VIALES:
        if w > 3.5: [r(q[k], q[k+1], .11) for k in range(0, len(q)-1) if k % 4 < 2]
    R = []                                                            # trozos cortos: cada uno sigue los cuadros del terreno
    for P, c in o:
        P = np.array(P); l = np.hypot(*(P[2]-P[1])); m = max(1, int(np.ceil(l/2.)))
        for k in range(m): a, z = k/m, (k+1)/m; R.append(([P[0]+(P[3]-P[0])*a, P[1]+(P[2]-P[1])*a, P[1]+(P[2]-P[1])*z, P[0]+(P[3]-P[0])*z], c))
    return np.array([p for p, _ in R]), np.array([c for _, c in R]), i
def agua(Z):
    """Lamina de La Estanca con el agua del juego (terreno con el material 182, como el rio): franjas de 48 m de este a oeste. El terreno de la orilla tapa lo que sobra. -> agua.json, en puntos del juego"""
    R, mal = [], 0; l = 8.; nx, ny = b.NX//8, b.NY//8; c = lambda i, j: np.stack([b.X0[0]+(i+.5)*l, b.X0[1]+(j+.5)*l], -1); I, Jj = np.meshgrid(np.arange(nx), np.arange(ny)); q = c(I, Jj); L = b.lago(q.reshape(-1, 2)).reshape(ny, nx); bajo = nd.minimum_filter(Z, 3)[1::2, 1::2][:ny, :nx] < b.AGUA+.05
    for j in range(0, ny-5, 6):
        m = (L[j:j+6] < 7).any(0); e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0]))
        for a, z in zip(e[::2], e[1::2]):
            mal += int((bajo[j:j+6, a:z] & (L[j:j+6, a:z] > 7)).sum()); n = max(1, int(np.ceil((z-a)*l/240)))
            for k in range(n): u, w = (b.juego(np.array([b.X0[0]+(a+(z-a)*t/n)*l, b.X0[1]+(j+3)*l])) for t in (k, k+1)); R.append([round(float(v), 2) for v in (*u, *w, b.AGUA-b.CIU["baja"])])
    json.dump(R, open(f"{b.SAL}/agua.json", "w")); print("lamina de agua:", round(float((L < 0).sum()*64/1e4), 1), "ha en", len(R), "franjas; cuadros donde el agua asomaria fuera del embalse:", mal)
def pieza(T, Q, C, Z, o):
    P = []
    for k, (m, h, s, c) in EST.items():
        X = T[T[:, 0] == k][:, 1:].reshape(-1, 3, 3).copy()
        if len(X): X[..., 2] += h+S.ALZA; X[..., :2] += b.X0; P.append((m, X, X[..., :2]/s, c))
    for c in np.unique(C, axis=0) if len(Q) else []:
        q = Q[(C == c).all(1)]; X = np.dstack([q, S.altura(Z, q.reshape(-1, 2)).reshape(-1, 4)+S.ALZA+(.035 if c[0] > .7 else .03)]); X = np.concatenate([X[:, [0, 1, 2]], X[:, [0, 2, 3]]]); P.append((S.EN, X, X[..., :2]/2, tuple(c)))
    out, n_, t = b"", 0, 0
    for m, X, uv, c in P:
        n = np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]); X[n[:, 2] < 0] = X[n[:, 2] < 0][:, ::-1]; uv = X[..., :2]/8. if m == S.AS else uv if m == S.CE else X[..., :2]/2.; g = np.abs(n[:, 2]) > 1e-5; X, uv = X[g], uv[g]
        if not len(X): continue
        uv = uv-np.floor(uv.reshape(-1, 2).min(0))
        for i in range(0, len(X), 21000):
            x = X[i:i+21000].reshape(-1, 3); N_ = S.normal(x[:, :2]); x = x-o; V, I = np.unique(np.column_stack([x[:, 0], x[:, 2], -x[:, 1], N_[:, 0], N_[:, 2], -N_[:, 1], uv[i:i+21000].reshape(-1, 2)*(1, -1)]).astype("<f4").round(3), axis=0, return_inverse=True); I = I.reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
            if not len(I): continue
            out += struct.pack("<3i", m, len(V), len(I))+V.astype("<f4").tobytes()+np.tile(np.append(np.clip(np.array(c)*128, 0, 255), 255), (len(V), 1)).astype(np.uint8).tobytes()+I.astype("<u2").tobytes(); n_ += 1; t += len(I)
    return struct.pack("<i", n_)+out, t
if __name__ == "__main__":
    Z = b.alturas(); D = b.distancia(); F = campos(orto()); Q, C, meta = pintura(); S.GR = np.gradient(Z, 4.); np.save(f"{b.SAL}/alturas.npy", Z); np.save(f"{b.SAL}/distancia.npy", D); np.save(f"{b.SAL}/campos.npy", F.astype(np.float16))
    open(f"{b.SAL}/distancia.bin", "wb").write(struct.pack("<2i3f", *D.shape, *b.X0, b.RECINTO)+D.astype("<f4").tobytes()); ax, ay = b.amplio(); json.dump(dict(x0=float(b.X0[0]), y0=float(b.X0[1]), recinto=b.RECINTO, ax=ax, ay=ay), open(f"{b.SAL}/cuadro.json", "w"))
    F += np.where(nd.zoom(D, 4, order=1)[:b.NY+1, :b.NX+1] > b.RECINTO-4, 99., 0.).astype(np.float32)      # la malla no pasa del recinto
    G = [(j, i) for j in range(0, len(Z)-16, 16) for i in range(9, Z.shape[1]-9, 18) if D[j:j+17, i-9:i+10].min() < b.RECINTO]; open(f"{b.SAL}/terreno.bin", "wb").write(struct.pack("<3i2f", len(G), *Z.shape, *b.X0)+Z.astype("<f4").tobytes()+np.array(G, "<i4").tobytes())
    agua(Z); cq = np.floor((Q.mean(1)-b.X0)/128).astype(int); out, col = [], []
    for j in range(b.NY//128):
        for i in range(b.NX//128):
            if D[j*32:j*32+33, i*32:i*32+33].min() >= b.RECINTO: continue
            T_, _ = S.loseta(F, Z, i*32, j*32, 32); k = (cq == (i, j)).all(1)
            if not len(T_): continue
            assert len(T_) < 89000; c = b.X0+(np.array([i, j])+.5)*128; o = np.array([*c, float(Z[j*32+16, i*32+16])]); p, t = pieza(T_, Q[k], C[k], Z, o); nom = f"mls_{i:02d}{j:02d}"
            out.append(struct.pack("<i", len(nom))+nom.encode()+struct.pack("<i", 1)+p); col.append(dict(t=nom, x=float(o[0]), y=float(o[2]), z=float(-o[1]), r=95., tri=t))
    open(f"{b.SAL}/suelo.bin", "wb").write(struct.pack("<i", len(S.MAT))+b"".join(struct.pack("<i", len(m))+m.encode() for m in S.MAT)+struct.pack("<i", len(out))+b"".join(out)); json.dump(col, open(f"{b.SAL}/suelo.json", "w"), indent=0)
    print(len(G), "losetas de terreno;", len(out), "de malla;", sum(c["tri"] for c in col), "triangulos; la mayor", max(c["tri"] for c in col), ";", len(Q), "trazos de pintura; MB", round(sum(map(len, out))/1e6, 1))
