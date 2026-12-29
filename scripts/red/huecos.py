"""Comprueba que el terreno llega hasta cada borde: sin escalones abiertos por los que se ve a traves del suelo.
Mira el borde exterior de la cuneta de cada carretera, el contorno de los cruces y el empalme con la autovia de SCS.
Uso: python scripts/red/huecos.py   (despues de relieve.py). Sale con error si encuentra alguno."""
import json, sys
import numpy as np
from solapes import leer
MARGEN = {"cuneta": .15, "cruce": .45, "empalme": .45}                # metros que puede quedar el terreno por debajo; el faldon del arcen tapa el resto

def bordes(v):
    P, E = [], []
    for e in [*v["enlaces"], dict(v["empalme"], via="autovia", de="scs", a="zaragoza")]:
        for t, o in zip(e["trozos"], np.array(e["nodos"], float)):
            for l in ("der", "izq"):
                if not t["aire"]: q = np.array(t[l], float)[:, 5]+o; P.append(q); E += [("cuneta", f"{e['via']} {e['de']}-{e['a']}")]*len(q)
    for p in v["piezas"]:
        c = np.array(p["centro"], float)
        for n in np.array(p["nodos"], float):                     # a los lados de cada boca, justo fuera del arcen
            d = n-c; d /= np.hypot(*d); n = n-d*.5
            for s in (-1, 1): q = n+s*np.array([-d[1], d[0]])*7.5; P.append([[q[0], p["y"], q[1]]]); E.append(("cruce", p["nombre"]))
    e = v["empalme"]; a, b = np.array(e["nodos"][0]), np.array(e["nodos"][-1]); d = (b-a)/np.linalg.norm(b-a); n = np.array([-d[2], 0, d[0]]); q = np.array([b+d*t+n*s*(17-9.75*t/60) for t in range(0, 61, 4) for s in (-1, 1)])
    P.append(q); E += [("empalme", "bifurcacion")]*len(q)
    q = np.array([a+d*3+n*l for l in range(-240, 241, 8) if abs(l) > 33]); P.append(q); E += [("empalme", "corte con el terreno de SCS")]*len(q)
    return np.vstack(P), E

def suelo(P, ruta="salida/relieve.bin"):
    """Altura de la loseta mas alta en cada punto; -1000 si no hay ninguna."""
    y = np.full(len(P), -1000.)
    for x, z, L, paso, lat, H in leer(ruta):
        k = np.flatnonzero((P[:, 0] >= x+lat[0]) & (P[:, 0] <= x+lat[-1]) & (P[:, 2] <= z) & (P[:, 2] >= z-L))
        if not len(k): continue
        f = (z-P[k, 2])/paso; i = np.minimum(f.astype(int), H.shape[0]-2); f = f-i; u = P[k, 0]-x; j = np.clip(np.searchsorted(lat, u)-1, 0, len(lat)-2); g = (u-lat[j])/(lat[j+1]-lat[j])
        y[k] = np.maximum(y[k], (H[i, j]*(1-g)+H[i, j+1]*g)*(1-f)+(H[i+1, j]*(1-g)+H[i+1, j+1]*g)*f)
    return y

if __name__ == "__main__":
    P, E = bordes(json.load(open("salida/relieve.json", encoding="utf-8"))); h = P[:, 1]-suelo(P); mal = [k for k in np.argsort(-h) if h[k] > MARGEN[E[k][0]]]
    print(f"{len(P)} puntos de borde; con hueco: {len(mal)}, en {len({E[k] for k in mal})} sitios")
    visto = set()
    for k in mal:
        if E[k] not in visto and len(visto) < 14: visto.add(E[k]); print(f"  {h[k]:6.2f} m  {E[k][0]} {E[k][1]}  {P[k].round(1).tolist()}")
    sys.exit(bool(mal))
