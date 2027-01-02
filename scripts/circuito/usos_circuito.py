"""Suelo de cada cuadro del terreno del circuito: asfalto para las ruedas en pista, viales y explanadas; tierra o pasto en el resto. -> salida/circuito/suelos_uso.bin
Igual que scripts/replica/suelos_uso.py. Uso: python scripts/circuito/usos_circuito.py (despues de suelo.py)"""
import os, struct, sys
import numpy as np
sys.path[:0] = ["scripts/circuito", "scripts/red", "scripts/datos"]
os.environ["NUMBA_CACHE_DIR"] = "salida/circuito/numba"; import base as b, usos as US, suelo_real as SR
from scipy.ndimage import map_coordinates as mc, minimum_filter
t = open(f"{b.SAL}/terreno.bin", "rb").read(); nl, ny, nx = struct.unpack_from("<3i", t); x0, y0 = struct.unpack_from("<2f", t, 12); Z = np.frombuffer(t, "<f4", ny*nx, 20).reshape(ny, nx); G = np.frombuffer(t, "<i4", nl*2, 20+ny*nx*4).reshape(-1, 2)
c, f = np.meshgrid(np.arange(16)+.5, np.arange(9)+.5, indexing="ij"); P = np.stack([np.stack([x0+4*(G[:, 1][:, None, None]+l*f), y0+4*(G[:, 0][:, None, None]+c)], -1) for l in (1, -1)], 1); r = P.reshape(-1, 2); gy, gx = np.gradient(Z, 4.); ij = [(r[:, 1]-y0)/4, (r[:, 0]-x0)/4]; inc = 1/np.sqrt(1+mc(gx, ij, order=1)**2+mc(gy, ij, order=1)**2)
q = b.juego(r); W = US.pesos(b.a_utm(r), q, np.zeros(len(r))); k = np.clip((.94-inc)/.08, 0, 1)*.9; W = W*(1-k)[:, None]; W[:, US.TIERRA] += k; W[:, US.TIERRA] += W[:, US.ROCA]*.8; W[:, US.ROCA] *= .2
a, b2, op = US.cuadros(W.reshape(-1, 9, 12)); F = np.load(f"{b.SAL}/campos.npy", mmap_mode="r"); C = np.minimum(np.minimum(F[0], F[1]), F[2]).astype(np.float32); C = np.ascontiguousarray(C);      # los caminos de tierra tambien ruedan como asfalto: en tierra vibra el volante
W_ = [(q, w) for i_, q, w, _ in b.VIALES if i_ in b.TIERRA]; [SR.tramos(C, q, np.full(len(q), w), *b.X0, 4.) for q, w in W_]; fi = minimum_filter(C, 5); i = np.round(r-(x0, y0)).astype(int); fi = fi[np.clip(i[:, 1], 0, F.shape[1]-1), np.clip(i[:, 0], 0, F.shape[2]-1)].reshape(a.shape) < .6
a, b2 = a+12*fi.astype("u1"), b2+12*fi.astype("u1"); o = np.stack([a.reshape(-1), b2.reshape(-1), op.reshape(-1) | 128], -1).astype("u1"); assert len(o) == nl*288; open(f"{b.SAL}/suelos_uso.bin", "wb").write(o.tobytes()); print(nl, "losetas;", f"asfalto para las ruedas {fi.mean():.0%}")
