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
    """Calzada de nuestra red, por su curva real: eje y a los lados hasta el borde del arcen (6 m) o de la acera (8 m)."""
    P = []; R = {(e["de"], e["a"], e["via"]): np.array(e["eje"], float) for e in json.load(open("data/red.json", encoding="utf-8"))["enlaces"]}; ac = {tuple(a) for a in json.load(open("data/tramo_vestido.json", encoding="utf-8"))["acera"]}
    for e in json.load(open("salida/relieve.json", encoding="utf-8"))["enlaces"]:
        x, n = R[e["de"], e["a"], e["via"]], np.array(e["nodos"], float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(x, axis=0).T))]
        sn = np.array([s[np.hypot(*(x-q[[0, 2]]).T).argmin()] for q in n]); y = np.interp(s, sn, n[:, 1]); d = np.gradient(x, axis=0); d /= np.hypot(*d.T)[:, None]; m = 8. if (e["de"], e["a"]) in ac else 6.
        for l in (-m, -m/2, 0, m/2, m): P.append(np.c_[x[:, 0]-d[:, 1]*l, y+(.15 if abs(l) == 8 else 0), x[:, 1]+d[:, 0]*l])      # la acera va 15 cm mas alta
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
