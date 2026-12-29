"""Comprueba que el fondo del rio queda por debajo del agua en todo el eje. Sale con 1 si no.   Uso: python scripts/red/fondo.py"""
import json, struct, sys
import numpy as np
from scipy.spatial import cKDTree
b = open("salida/relieve.bin", "rb").read(); n, = struct.unpack_from("<i", b, 0); o = 4; P = []
for _ in range(n):
    x, h, z, h1 = struct.unpack_from("<4f", b, o); L, paso, nf, nc = struct.unpack_from("<4i", b, o+16); o += 32; c = (nf+1)*(nc+1)
    v = np.frombuffer(b, "<f4", c*12, o).reshape(-1, 6); o += c*48+2*(nf*nc*3+1)
    if paso == 4: P.append(v[:, :3]+[x, h, z])
assert o == len(b); P = np.concatenate(P); A = np.array(json.load(open("salida/paisaje.json"))["agua"]); s = np.arange(7)/7
E = np.concatenate([A[i]+(A[i+1]-A[i])*s[:, None] for i in range(len(A)-1)]); E[:, 1] = np.repeat(A[1:, 1], 7)
sys.path[:0] = ["scripts/red"]; import ciudad as CI                                 # dentro de la ciudad el fondo es su propio terreno
E = E[np.hypot(*(E[:, [0, 2]]-CI.ALC).T) > CI.C1+20]
d, k = cKDTree(P[:, [0, 2]]).query(E[:, [0, 2]], k=3); f = P[k, 1].max(1)-E[:, 1]; salto = A[:-1][np.diff(A[:, 1]) != 0][:, [0, 2]]
malo = (f > -.3) & (cKDTree(salto).query(E[:, [0, 2]])[0] > 12)      # el salto del azud asoma, como debe
print(f"rio: {len(f)} puntos del eje; fondo respecto al agua de {f.min():.1f} a {f.max():.1f} m; sin agua {malo.sum()}", [[int(q[0]), int(q[2]), round(float(u), 1)] for q, u in zip(E[malo], f[malo])][::8][:12]); sys.exit(bool(malo.any()))
