"""Comprueba que ningun cuadro de terreno propio con vegetacion queda debajo de una calzada: las plantas atraviesan el asfalto.
Uso: python scripts/red/matorral.py   (despues de relieve.py). Sale con error si encuentra alguno."""
import json, struct, sys
import numpy as np
from solapes import FILAS, puntos_scs
ALTO = 9.                                                          # las plantas de un terreno mas hondo que esto no llegan a la calzada

def empalme():
    """Puntos (x, y, z) de los 180 m de autovia y bifurcacion que unen la de SCS con nuestra N-232, con 14 m a cada lado."""
    a = next(x for x in json.load(open("salida/scs.json")) if x["uid"] == "35358868340f0001"); p = np.array(a["nodos"][-1], float)
    b = np.array(next(e for e in json.load(open("data/red.json", encoding="utf-8"))["enlaces"] if e["de"] == "zaragoza")["eje"][0]); d = b-p[[0, 2]]; L = np.hypot(*d); d /= L
    return np.array([[p[0]+d[0]*t-d[1]*l, p[1], p[2]+d[1]*t+d[0]*l] for t in np.arange(0, L+1, 6) for l in (-14, -7, 0, 7, 14)])

def propias():
    """Calzada de nuestra red: eje y 5 m a cada lado."""
    P = []
    for e in json.load(open("salida/relieve.json", encoding="utf-8"))["enlaces"]:
        n = np.array(e["nodos"], float)
        for a, b in zip(n, n[1:]):
            d = (b-a)[[0, 2]]; d = d/np.hypot(*d); t = np.linspace(0, 1, 8)[:, None]
            for l in (-5, 0, 5): P.append(a+(b-a)*t+np.array([-d[1]*l, 0, d[0]*l]))
    return np.vstack(P)

def cuadros(ruta="salida/relieve.bin"):
    """(x0, x1, z0, z1, alturas, con vegetacion) de cada loseta; una fila por cuadro."""
    b = open(ruta, "rb").read(); o = 4
    for _ in range(struct.unpack_from("<i", b)[0]):
        x, y, z, _y, L, paso, nf, nc = struct.unpack_from("<4f4i", b, o); o += 32; H = []
        for _l in (0, 1): v = np.frombuffer(b, "<f4", (nc+1)*(nf+1)*6, o).reshape(nc+1, nf+1, 6); o += v.nbytes; H.append(v[..., 1]+y)
        for sg, h in zip((1, -1), H):
            q = np.frombuffer(b, "u1", nc*nf*3, o).reshape(nc, nf, 3); o += nc*nf*3; clase = b[o]; o += 1
            yield x, z, paso, sg, np.array(FILAS[:nf+1], float), h, (q[..., 2] & 128 == 0) & (clase != 255)

def bajo_calzada(P):
    for x, z, paso, sg, lat, h, veg in cuadros():
        u, w = (P[:, 0]-x)*sg, (z-P[:, 2])/paso; k = np.flatnonzero((u > 0) & (u < lat[-1]) & (w > 0) & (w < veg.shape[0]))
        if not len(k) or not veg.any(): continue
        i, j = w[k].astype(int), np.searchsorted(lat, u[k])-1; d = P[k, 1]-h[i, j]; m = veg[i, j] & (d < ALTO) & (d > -30)
        for kk, dd in zip(k[m], d[m]): yield int(kk), float(dd), paso

if __name__ == "__main__":
    mal = 0
    for nom, P in (("empalme de Zaragoza", empalme()), ("carreteras de SCS", puntos_scs()[0]), ("nuestra red", propias())):
        S = list(bajo_calzada(P)); n = len({k for k, *_ in S}); mal += n; print(f"{nom}: {len(P)} puntos, {n} con matorral debajo", [P[k].round().tolist() for k, *_ in S[:3]])
    sys.exit(bool(mal))
