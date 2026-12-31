"""Suelo del campo dentro de la ciudad: cultivo, pasto, matorral, tierra... segun el uso real, igual que en las afueras.
Lee salida/replica/terreno.bin (losetas) -> salida/replica/suelos_uso.bin: por loseta, lado derecho e izquierdo, 16 x 9 cuadros de 3 bytes.   Uso: python scripts/replica/suelos_uso.py"""
import struct, sys
import numpy as np
sys.path[:0] = ["scripts/red", "scripts/datos"]
import ciudad as CI, relieve as RE, usos as US
b = open("salida/replica/terreno.bin", "rb").read(); nl, ny, nx = struct.unpack_from("<3i", b); G = np.frombuffer(b, "<i4", nl*2, 20+ny*nx*4).reshape(-1, 2)
c, f = np.meshgrid(np.arange(16)+.5, np.arange(9)+.5, indexing="ij"); S = []
for l in (1, -1): S.append(np.stack([CI._x0+4*(G[:, 1][:, None, None]+l*f), CI._y0+4*(G[:, 0][:, None, None]+c)], -1))
P = np.stack(S, 1); X = np.stack([CI._C*P[..., 0]+CI._S*P[..., 1]+CI.CIU["x"], CI._S*P[..., 0]-CI._C*P[..., 1]+CI.CIU["z"]], -1)      # losetas, lados, a lo largo, a lo ancho
q = X.reshape(-1, 2); gx, gy = np.gradient(np.asarray(CI._Z), 4.)[::-1]; from scipy.ndimage import map_coordinates as mc
r = P.reshape(-1, 2); ij = [(r[:, 1]-CI._y0)/4, (r[:, 0]-CI._x0)/4]; inc = 1/np.sqrt(1+mc(gx, ij, order=1)**2+mc(gy, ij, order=1)**2)
U, n = RE.a_real(q); W = US.pesos(U, q, 0*n); k = np.clip((.94-inc)/.08, 0, 1)*.9; W = W*(1-k)[:, None]; W[:, US.TIERRA] += k      # tierra en los taludes
W[:, US.TIERRA] += W[:, US.ROCA]*.8; W[:, US.ROCA] *= .2
a, b2, op = US.cuadros(W.reshape(-1, 9, 12))
# Bajo calzada, acera y explanada, el mismo suelo pero de asfalto para las ruedas (clase + 12): con tierra, el volante vibraba (Ruben, 2026-12-31)
from scipy.ndimage import minimum_filter
F = np.load("salida/replica/campos.npy", mmap_mode="r"); x0, y0 = struct.unpack_from("<2f", b, 12); firme = minimum_filter(np.minimum(np.minimum(F[0], F[3]), F[5]), 5)
ij = np.round(r-(x0, y0)).astype(int); firme = firme[np.clip(ij[:, 1], 0, F.shape[1]-1), np.clip(ij[:, 0], 0, F.shape[2]-1)].reshape(a.shape) < .6
print(f"cuadros de asfalto para las ruedas: {firme.mean():.0%}"); a, b2 = a+12*firme.astype("u1"), b2+12*firme.astype("u1"); o = np.stack([a.reshape(-1), b2.reshape(-1), op.reshape(-1) | 128], -1).astype("u1"); assert len(o) == nl*2*144
open("salida/replica/suelos_uso.bin", "wb").write(o.tobytes()); print(nl, "losetas; suelos:", dict(zip("pasto labrado rastrojo olivar matorral pinar roca urbano hierba ribera tierra asfalto".split(), np.bincount(a.reshape(-1) % 12, minlength=12).tolist())))
