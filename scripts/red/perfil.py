"""Perfil de la Ruta del Silencio: altitud real (MDT25 del IGN) frente a la del juego, las dos a lo largo de nuestro trazado.
-> docs/imagenes/perfil_silencio.png. Uso: python scripts/red/perfil.py   (despues de relieve.py)"""
import json, os, sys
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.ndimage import map_coordinates
sys.path[:0] = ["scripts/red", "scripts/datos"]; import relieve as RE
R = {(e["de"], e["a"]): e for e in json.load(open("salida/relieve.json", encoding="utf-8"))["enlaces"]}; P = []; hitos = [(0., "Gargallo")]; L = 0.
for (de, a), n in (("gargallo", "ejulve"), "Ejulve"), (("ejulve", "cantavieja"), "Cantavieja"):
    e = R.get((de, a)); q = np.array((e or R[a, de])["nodos"], float); q = q if e else q[::-1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]+L; P.append(np.c_[s, q]); L = s[-1]; hitos.append((L, n))
P = np.vstack(P); xz = P[:, [1, 3]]; U, _ = RE.a_real(xz); real = map_coordinates(RE.TG, [(4570000-U[:, 1])/25-.5, (U[:, 0]-700000)/25-.5], order=1); J = json.load(open("data/silencio.json", encoding="utf-8"))
v = np.array(J["villarluengo_cantavieja"][0])+J["mueve"]; hitos.append((P[np.hypot(*(xz-v).T).argmin(), 0], "Villarluengo")); y = P[:, 2]; m = np.abs(np.diff(y))/np.maximum(np.diff(P[:, 0]), .1)
r = np.corrcoef(real, y)[0, 1]; print(f"{L:.0f} m; real de {real.min():.0f} a {real.max():.0f} m; juego de {y.min():.0f} a {y.max():.0f} m; parecido de la forma (correlacion) {r:.2f}; pendiente maxima {m.max():.1%}")
fig, ax = plt.subplots(figsize=(13, 4.6)); ax.plot(P[:, 0], real, color="#8a8378", lw=2); ax.set_ylabel("Altitud real (m)", color="#6b655c"); ax.set_xlabel("Metros de juego desde Gargallo"); b = ax.twinx(); b.plot(P[:, 0], y, color="#c4562e", lw=2.4); b.set_ylabel("Altura en el juego (m)", color="#c4562e")
for s, n in hitos: ax.axvline(s, color="0.8", lw=1, zorder=0); ax.text(s, 1.02, n, transform=ax.get_xaxis_transform(), ha="center", fontsize=10)
for x in (ax, b): x.spines["top"].set_visible(False)
ax.set_xlim(0, L); fig.tight_layout(); os.makedirs("docs/imagenes", exist_ok=True); fig.savefig("docs/imagenes/perfil_silencio.png", dpi=90)
