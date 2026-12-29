"""El rio Guadalope en el juego: eje de OpenStreetMap pasado a la escala del mapa y sitios donde lo cruza nuestra red.
Lo usa relieve.py. Uso suelto: python scripts/red/rio.py   (lista los cruces)"""
import json, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
sys.path[:0] = ["scripts/datos", "scripts/red"]
from tramos_geo import ALC, C1, plano
def _g(la, lo): return plano(la, lo)
def eje(radio=1700., paso=6.):
    """Eje del rio cada 'paso' metros, de aguas arriba (suroeste) a aguas abajo."""
    W = [np.array([_g(p["lat"], p["lon"]) for p in e["geometry"]]) for e in json.load(open("data/osm/agua.json", encoding="utf-8"))["elements"] if e.get("tags", {}).get("name") == "Río Guadalope" and e["tags"].get("waterway") == "river" and "geometry" in e]
    L = max(W, key=len) if not W else next(w for w in sorted(W, key=len, reverse=True) if np.hypot(*(w-ALC).T).min() < 600); W = [w for w in W if w is not L]; ok = True
    while ok:                                                      # une los trozos por los extremos, en el sentido de la corriente
        ok = False
        for i, w in enumerate(W):
            if np.hypot(*(w[0]-L[-1])) < 1: L = np.vstack([L, w[1:]]); W.pop(i); ok = True; break
            if np.hypot(*(w[-1]-L[0])) < 1: L = np.vstack([w[:-1], L]); W.pop(i); ok = True; break
    r = np.hypot(*(L-ALC).T); k = np.flatnonzero(r < radio); a, b = k[0], k[-1]; L = L[a:b+1]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; s, u = np.unique(s, return_index=True); L = L[u]
    q = np.arange(0, s[-1], paso); x = np.c_[np.interp(q, s, L[:, 0]), np.interp(q, s, L[:, 1])]
    c = np.ones(5)/5; y = np.pad(x, ((2, 2), (0, 0)), mode="edge"); return np.c_[np.convolve(y[:, 0], c, "valid"), np.convolve(y[:, 1], c, "valid")]
def corte(P, Q):
    """Cruces entre dos lineas: (indice en P, indice en Q)."""
    S = []
    for i, k in enumerate(cKDTree((Q[:-1]+Q[1:])/2).query_ball_point((P[:-1]+P[1:])/2, 12)):
        for j in k:
            r, s = P[i+1]-P[i], Q[j+1]-Q[j]; D = r[0]*s[1]-r[1]*s[0]; w = Q[j]-P[i]
            if abs(D) > 1e-9 and 0 <= (w[0]*s[1]-w[1]*s[0])/D < 1 and 0 <= (w[0]*r[1]-w[1]*r[0])/D < 1: S.append((i, j))
    return S
# Fuera, los meandros salen aplastados por el cambio de escala: los dos extremos van dibujados a mano y cruzan las carreteras de frente
ARRIBA = [(-50040, 49900), (-49950, 49720), (-49830, 49550), (-49720, 49430)]; ABAJO = [(-47440, 47960), (-47340, 47740), (-47260, 47480)]
def al_fondo(G, alt, ancho=44, paso=2):
    """Lleva el eje (un punto cada 74 m en OSM) al fondo del cauce del terreno real: camino de menor altura con giros suaves."""
    u = np.gradient(G, axis=0); u /= np.hypot(*u.T)[:, None]; n = np.c_[-u[:, 1], u[:, 0]]; o = np.arange(-ancho, ancho+1, paso); H = alt(G[:, None]+n[:, None]*o[None, :, None]); H = H-H.min(1)[:, None]+np.abs(o)*.002
    P = np.abs(o[:, None]-o[None])*.06; C = H[0]; V = []
    for h in H[1:]: T = C[None]+P; k = T.argmin(1); V.append(k); C = T[np.arange(len(o)), k]+h
    i = [int(C.argmin())]
    for k in V[::-1]: i.append(int(k[i[-1]]))
    return G+n*gaussian_filter1d(o[i[::-1]].astype(float), 2)[:, None]
def rio(R):
    """Eje del rio. Dentro de la ciudad, el real; fuera se separa de rotondas, cruces y carreteras que no cruza."""
    G = eje(); k = np.flatnonzero(np.hypot(*(G-ALC).T) < C1); G = G[k[0]:k[-1]+1]       # al este sale unos metros del circulo y vuelve a entrar
    import ciudad as CI; d = np.hypot(*(G-ALC).T) < C1; G = np.where(d[:, None], al_fondo(G, CI.alt), G)
    P = np.vstack([ARRIBA, G, ABAJO]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.arange(0, s[-1], 6.); G = np.c_[np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])]
    L = [np.array(e["eje"], float) for e in R["enlaces"]]; C = [(np.array(p["centro"]), {"R": 62., "G": 80., "E": 80.}.get(p["tipo"][0], 48.)) for p in R["piezas"]]; fuera = np.hypot(*(G-ALC).T) > C1+20; lado = {}
    for k, x in enumerate(L):
        if len(corte(x, G)) % 2: continue                          # la cruza de verdad: ahi va un puente
        d, j = cKDTree(x).query(G); c = d < 60
        if c.any(): u = np.gradient(x, axis=0)[j]; lado[k] = np.sign(np.sum((u[:, 0]*(G-x[j])[:, 1]-u[:, 1]*(G-x[j])[:, 0])[c])) or 1.
    for it in range(400):
        A = G.copy()
        for c, r in C:
            v = G-c; d = np.hypot(*v.T); k = (d < r) & fuera; G[k] += v[k]/np.maximum(d[k], 1)[:, None]*(r-d[k])[:, None]*.5
        for q, s in lado.items():
            x = L[q]; d, j = cKDTree(x).query(G); u = np.gradient(x, axis=0)[j]; u /= np.hypot(*u.T)[:, None]; n = np.c_[-u[:, 1], u[:, 0]]*s; h = ((G-x[j])*n).sum(1); k = (d < 70) & (h < 30) & (h > -60) & (np.abs(((G-x[j])*u).sum(1)) < 8) & fuera; G[k] += n[k]*((30-h[k])*.4)[:, None]
        S = .25*G[:-2]+.5*G[1:-1]+.25*G[2:]; k = fuera[1:-1]; G[1:-1][k] = S[k]
        if it > 60 and np.abs(G-A).max() < .02: break
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(G, axis=0).T))]; q = np.arange(0, s[-1], 6.); return np.c_[np.interp(q, s, G[:, 0]), np.interp(q, s, G[:, 1])]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); R = json.load(open("data/red.json", encoding="utf-8")); G = rio(R); print("rio:", len(G), "puntos,", G[0].round(), "->", G[-1].round()); t = cKDTree(G)
    for e in R["enlaces"]:
        x = np.array(e["eje"]); d = t.query(x)[0]
        for i, j in corte(x, G): s = np.r_[0, np.cumsum(np.hypot(*np.diff(x, axis=0).T))]; print("cruce", e["via"], e["de"], e["a"], f"a {s[i]:.0f} de {s[-1]:.0f} m", x[i].round(), "rio", j)
        if d.min() < 30 and not corte(x, G): print("  cerca:", e["via"], e["de"], e["a"], round(d.min()), (d < 25).sum(), "puntos")
    for p in R["piezas"]:
        d = t.query(p["centro"])[0]
        if d < 50: print("  pieza cerca:", p["nombre"], round(d))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11, 11)); [ax.plot(*np.array(e["eje"]).T, "k", lw=2) for e in R["enlaces"]]; ax.plot(*eje().T, c="#9cf", lw=1); ax.plot(*G.T, c="b", lw=3)
    for b in json.load(open("data/tramo_vestido.json", encoding="utf-8"))["edificios"]: ax.fill(*np.array(b["planta"]).T, c="#c96")
    ax.set_xlim(-50700, -46900); ax.set_ylim(50200, 46400); ax.set_aspect("equal"); fig.tight_layout(); fig.savefig("salida/rio.png", dpi=75)
