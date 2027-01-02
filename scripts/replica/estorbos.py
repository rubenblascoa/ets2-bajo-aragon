"""Nada puede estorbar en las calles de la ciudad: ni arboles propios, ni plantas o terreno de las afueras. Sale con 1 si algo pisa.
Uso: python scripts/replica/estorbos.py   (despues de relieve.py y arboles.py)"""
import json, struct, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path[:0] = ["scripts/red", "scripts/datos"]
import ciudad as CI, hueco as CM
CI_juego = lambda q: np.c_[CI._C*q[:, 0]+CI._S*q[:, 1]+CI.CIU["x"], CI._S*q[:, 0]-CI._C*q[:, 1]+CI.CIU["z"]]
from solapes import FILAS
from tramos_geo import rad_l
F = np.array(FILAS, float); q, w, lat = [], [], []
CIR = json.load(open("salida/circuito/red_ciudad.json", encoding="utf-8"))["vias"]      # MotorLand usa los mismos metros que la ciudad
for v in json.load(open("salida/replica/red_ciudad.json", encoding="utf-8"))["vias"]+CIR:
    p = np.array(v["p"]); g = np.gradient(p[:, :2], axis=0) if len(p) > 2 else np.tile(p[-1, :2]-p[0, :2], (len(p), 1)); g = g/(np.hypot(*g.T)[:, None]+1e-9); nn = np.column_stack([-g[:, 1], g[:, 0], np.zeros(len(p))])*v["w"]/2*.9
    for a, b, m, m2 in zip(p, p[1:], nn, nn[1:]): k = max(2, int(np.hypot(*(b-a)[:2]))+1); q.append(a+(b-a)*np.linspace(0, 1, k)[:, None]); w += [v["w"]/2]*k; lat.append(np.repeat(np.array([q[-1]+(m+(m2-m)*np.linspace(0, 1, k)[:, None])*s for s in (1, -1)]), 1, 0).reshape(-1, 3))
q = np.vstack(q); w = np.array(w); AL = np.vstack(lat); AL = AL[(rad_l(AL[:, :2]) < CI.C1) | (AL[:, 0] < -2375) & (CM.lejos(CI_juego(AL)) < -4)]; mundo = lambda q: np.c_[CI._C*q[:, 0]+CI._S*q[:, 1]+CI.CIU["x"], q[:, 2]-CI.BAJA, CI._S*q[:, 0]-CI._C*q[:, 1]+CI.CIU["z"]]; X0 = mundo(q); X = np.vstack([X0, mundo(AL)])      # el eje y los dos bordes
A = np.array([a[:2] for a in json.load(open("salida/replica/arboles.json"))["arboles"]+json.load(open("salida/circuito/arboles.json"))["arboles"]]); d, i = cKDTree(q[:, :2]).query(A); mal = int((d < w[i]+.6).sum())
b = open("salida/relieve.bin", "rb").read(); n, = struct.unpack_from("<i", b); o = 4; V = []; tapa = 0; peor = []; T = cKDTree(X[:, [0, 2]]); TE = cKDTree(X0[:, [0, 2]])
for _ in range(n):
    x, y, z, _h = struct.unpack_from("<4f", b, o); L, paso, nf, nc = struct.unpack_from("<4i", b, o+16); o += 32; lat = F[:nf+1]
    H = [np.frombuffer(b, "<f4", (nc+1)*(nf+1)*6, o+s*(nc+1)*(nf+1)*24).reshape(nc+1, nf+1, 6)[..., 1]+y for s in (0, 1)]; o += 2*(nc+1)*(nf+1)*24
    k = np.array(T.query_ball_point([x, z-L/2], np.hypot(lat[-1], L/2)), int); k = k[(np.abs(X[k, 0]-x) < lat[-1]) & (X[k, 2] <= z) & (X[k, 2] >= z-L)] if len(k) else k
    if len(k):
        u = X[k, 0]-x; s = (u < 0).astype(int); j = np.clip(np.searchsorted(lat, abs(u), "right")-1, 0, nf-1); fx = (abs(u)-lat[j])/(lat[j+1]-lat[j]); c = (z-X[k, 2])/paso; r = np.minimum(c.astype(int), nc-1); c = c-r; HH = np.stack(H)
        h = (HH[s, r, j]*(1-fx)+HH[s, r, j+1]*fx)*(1-c)+(HH[s, r+1, j]*(1-fx)+HH[s, r+1, j+1]*fx)*c-X[k, 1]; m = h > .15; tapa += int(m.sum()); peor += [(round(float(v), 2), X[t].round().tolist(), paso) for v, t in zip(h[m], k[m])]
    for s in (1, -1):
        t = np.frombuffer(b, "u1", nc*nf*3, o).reshape(nc, nf, 3); o += nc*nf*3; cl = b[o]; o += 1
        if cl != 255: c, f = np.nonzero(t[..., 2] < 128); len(c) and V.append(np.c_[x+s*(lat[f]+lat[f+1])/2, z-(c+.5)*paso])
assert o == len(b); V = np.vstack(V); d, i = TE.query(V); pl = int((d < w[i]+3).sum())
print(f"calles: {len(X)} puntos; arboles en la calzada {mal}; plantas de fuera {pl}; puntos tapados por terreno de fuera {tapa}", sorted(peor, reverse=True)[:5]); sys.exit(bool(mal or pl or tapa))
