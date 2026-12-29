"""Comprueba que ninguna loseta de terreno propia queda por encima de una carretera o un cruce de SCS. Sale con error si alguna lo tapa.
Uso: python scripts/red/solapes.py   (despues de relieve.py)"""
import json, struct, sys
import numpy as np
FILAS = [0, 1, 2, 3, 5, 11, 17, 27, 37, 47, 67, 107, 157, 207]

def leer(ruta="salida/relieve.bin"):
    """Losetas del binario: (x, z, largo, paso, posiciones laterales, alturas[a lo largo, a lo ancho])."""
    b = open(ruta, "rb").read(); o = 4
    for _ in range(struct.unpack_from("<i", b)[0]):
        x, y, z, _y2, L, paso, nf, nc = struct.unpack_from("<4f4i", b, o); o += 32; H = []
        for _lado in (0, 1):
            v = np.frombuffer(b, "<f4", (nc+1)*(nf+1)*6, o).reshape(nc+1, nf+1, 6); o += v.nbytes; H.append(v[..., 1]+y)
        o += 2*(nf*nc*3+1)
        yield x, z, L, paso, np.array([-v for v in FILAS[nf:0:-1]]+FILAS[:nf+1], float), np.concatenate([H[1][:, :0:-1], H[0]], 1)

def puntos_scs(ruta="salida/scs.json", cada=8.):
    """Puntos (x, y, z, etiqueta) sobre las carreteras (por su curva real, con 14 m a cada lado: hay autovias) y los cruces de SCS (8 m)."""
    P, E = [], []
    for a in json.load(open(ruta)):
        if a["tipo"] not in ("Road", "Prefab") or not a["nodos"]: continue
        n = np.array(a["nodos"], float); c = n.mean(0)
        via = a["tipo"] == "Road"; k = np.array(a["curva"], float) if via else None
        for p, q in (zip(k, k[1:]) if via else [(c, m) for m in n]):
            t = np.linspace(0, 1, max(2, int(np.linalg.norm(q-p)/cada)+1))[:, None]; m = p+(q-p)*t; d = (q-p)[[0, 2]]; d = np.array([-d[1], d[0]])/max(np.hypot(*d), 1e-6)
            for lat in ((-14, -7, 0, 7, 14) if via else (-8, 0, 8)): P.append(m+np.array([d[0]*lat, 0, d[1]*lat])); E += [f"{a['tipo']} {a['nombre']} {a['uid']}"]*len(m)
    return np.vstack(P), np.array(E)

def solapes(losetas, P, margen=.1):
    """(metros por encima, indice de punto, paso de la loseta) de cada punto tapado."""
    for x, z, L, paso, lat, H in losetas:
        k = np.flatnonzero((P[:, 0] > x+lat[0]) & (P[:, 0] < x+lat[-1]) & (P[:, 2] < z) & (P[:, 2] > z-L))
        if not len(k): continue
        fz = (z-P[k, 2])/paso; i = np.minimum(fz.astype(int), H.shape[0]-2); fz -= i; u = P[k, 0]-x; j = np.clip(np.searchsorted(lat, u)-1, 0, len(lat)-2); fx = (u-lat[j])/(lat[j+1]-lat[j])
        h = (H[i, j]*(1-fx)+H[i, j+1]*fx)*(1-fz)+(H[i+1, j]*(1-fx)+H[i+1, j+1]*fx)*fz-P[k, 1]
        for kk, hh in zip(k, h):
            if hh > margen: yield float(hh), int(kk), paso

if __name__ == "__main__":
    from matorral import propias
    O = propias(); T = sorted(solapes(leer(), O), reverse=True); n = len({k for _, k, _ in T})
    print(f"nuestra red: {len(O)} puntos, tapados {n}", [(round(h, 1), O[k].round().tolist()) for h, k, _ in T[:4]])
    if n: sys.exit(1)
    P, E = puntos_scs(); S = sorted(solapes(leer(), P), reverse=True)
    print(f"{len(P)} puntos de SCS; tapados por terreno propio: {len(S)}, en {len({E[k] for _, k, _ in S})} carreteras o cruces")
    for h, k, paso in S[:12]: print(f"  {h:5.1f} m por encima; loseta de paso {paso}; {P[k].round(1).tolist()} {E[k]}")
    sys.exit(bool(S))
