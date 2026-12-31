"""Allana el terreno bajo las calles: a lo ancho, llanas; a lo largo, con su pendiente real. El modelo del IGN (5 m) las deja inclinadas con la ladera.
-> salida/replica/nivel.npy (metros que se suman en escena.alt, rejilla de 4 m) y alturas.npy. Uso: python scripts/replica/nivelar.py   (antes que red_ciudad.py). Sale con 1 si queda mas del 3 % de calle con peralte de mas del 8 %."""
import os, sys
import numpy as np
sys.path[:0] = ["scripts/replica"]; F = "salida/replica/nivel.npy"
if os.path.exists(F): os.remove(F)                                   # escena.alt, sin corregir
import escena as e
from puentes import PUENTES
from scipy.spatial import cKDTree
G = np.dstack(np.meshgrid(np.arange(0, e.LX+1, 4.)+e.X0[0], np.arange(0, e.LY+1, 4.)+e.X0[1])); Z = e.alt(G); Q, H, M = [], [], []
V = [v for v in e.VIAS if v["hw"] not in ("track", "pedestrian") and v["id"] not in PUENTES and len(v["q"]) > 1]
A_ = [e.nd.gaussian_filter1d(e.alt(v["q"]), 4, mode="nearest") for v in V]
def orilla(p, d):
    """Apoyo de un puente en p (d: hacia el rio). El IGN redondea la orilla y la calle bajaba por el talud (6 m en Galan Bergua): se queda a la altura que lleva la calle 20 a 35 m antes, bajando como mucho un 5 %."""
    r = [np.hypot(*(v["q"]-p).T) for v in V]; ant = [((v["q"]-p)@d < 5) for v in V]; z = np.concatenate([h[(x > 20) & (x < 35) & a] for h, x, a in zip(A_, r, ant)])
    if not len(z): return 0.
    z = float(np.percentile(z, 75)); s = 0.
    for v, h, x, a in zip(V, A_, r, ant):
        if x.min() > 6: continue                                     # solo las calles que llegan al puente, no la que pasa por debajo
        k = (x < 25) & a; w = np.maximum(h[k], z-.05*(25-x[k])); s = max(s, float((w-h[k]).max(initial=0))); h[k] = w
    return s
for i, q in PUENTES.items():
    for p, d in ((q[0], q[-1]-q[0]), (q[-1], q[0]-q[-1])): print("apoyo del puente", i, p.round().tolist(), "sube %.1f m" % orilla(p, d/np.hypot(*d)))
for i, q in PUENTES.items():                                       # el tablero acaba hasta 8 m antes que el puente de OSM: ese trozo, a la altura de la calle (4 m, y otros 4 que ya cubre el suavizado); lo que quede bajo el tablero lo hunde red_ciudad.py
    m_ = next((float(np.median(v["m"])) for v in e.VIAS if v["id"] == i), 4.)
    for p, d in ((q[0], q[-1]-q[0]), (q[-1], q[0]-q[-1])):
        r, h = min((float(np.hypot(*(v["q"]-p).T).min()), float(h[np.hypot(*(v["q"]-p).T).argmin()])) for v, h in zip(V, A_))
        if r < 6: f = np.arange(1., 5.); Q.append(p+d/np.hypot(*d)*f[:, None]); H.append(np.full(len(f), h)); M.append(np.full(len(f), m_))
for v, h in zip(V, A_): Q.append(v["q"]); H.append(h); M.append(v["m"])
Q, H, M = np.vstack(Q), np.concatenate(H), np.concatenate(M); q = G.reshape(-1, 2); d, i = cKDTree(Q).query(q, k=24, distance_upper_bound=20.); ok = np.isfinite(d); i = np.where(ok, i, 0); ex = np.where(ok, d-M[i], 99.); d = np.where(ok, d, 99.)
w = np.exp(-(d**2-d.min(1)[:, None]**2)/18)*ok; t = (w*H[i]).sum(1)/np.maximum(w.sum(1), 1e-9); u = np.clip((ex.min(1)-3.5)/7.5, 0, 1); b = 1-u*u*(3-2*u); C = np.where(ok.any(1), b*(t-Z.ravel()), 0.).reshape(Z.shape).astype(np.float32)
np.save(F, C); np.save("salida/replica/alturas.npy", Z+C); n_ = Z+C
def alto(p, A): x = (p-e.X0)/4; return e.nd.map_coordinates(A, x.T[::-1], order=1)
o = {}; dentro = np.concatenate([e.rad(v["q"]) < 1290 for v in V])      # fuera del mapa todo sale llano: no cuenta
for nom, A in (("antes", Z), ("ahora", n_)):
    s = np.concatenate([abs(alto(v["q"]+v["nn"]*v["m"][:, None], A)-alto(v["q"]-v["nn"]*v["m"][:, None], A))/np.maximum(2*v["m"], 2) for v in V])[dentro]; o[nom] = s; print(nom, "peralte medio %.3f; mas del 8 %%: %.3f; mas del 15 %%: %.3f; maximo %.2f" % (s.mean(), (s > .08).mean(), (s > .15).mean(), s.max()))
print("terreno movido: hasta %.1f m; mas de 1 m en %.1f ha" % (abs(C).max(), (abs(C) > 1).sum()*16/1e4)); sys.exit(bool((o["ahora"] > .08).mean() > .03))
