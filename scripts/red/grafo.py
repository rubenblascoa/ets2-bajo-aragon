"""Grafo de carreteras de la zona, sacado de OSM y ya en coordenadas del juego.

Vertices: cruces (o rotondas enteras, reducidas a un punto) y extremos. Aristas: tramos entre ellos, con su trazado.
Los cruces que en el juego quedarian mas juntos que lo que ocupa una pieza se funden en uno.
"""
import json, math, sys
from collections import defaultdict
import numpy as np
sys.path[:0] = ["scripts/datos"]
from tramos_geo import plano

VENTANA = (-50330, 46000, -47900, 49520)           # x0, z0, x1, z1: termino de Alcañiz y enlace con Zaragoza
# Carreteras de la v0.1. Lo que no entra, con su motivo, en docs/carreteras.md
REFS = "N-232 N-232a N-211 N-211a N-420 A-1415 TE-35 TE-V-7033 TE-V-7032 A-2405 A-1409 A-1408 A-1410 A-2407 TE-V-1336".split()
NOMBRES = ["Avenida Aragón", "Avenida Galán Bergua", "Ronda Belchite", "Ronda de Caspe", "Camino de la Vía", "Camino San Antonio"]
JUNTAR = 62.                                       # m de juego: dos piezas mas juntas no caben

def vias():
    V = {}
    for f in ("carreteras", "enlaces_sin_ref", "salidas", "alcaniz_vias", "viario"):
        for w in json.load(open(f"data/osm/{f}.json", encoding="utf-8"))["elements"]:
            if w["type"] == "way" and "geometry" in w: V.setdefault(w["id"], w)
    return V

def clave(g): return round(g["lat"], 7), round(g["lon"], 7)

def grafo():
    V = vias(); dentro = lambda p: VENTANA[0] <= p[0] <= VENTANA[2] and VENTANA[1] <= p[1] <= VENTANA[3]
    P, rep, rot = {}, {}, set()
    def pos(g):
        k = clave(g)
        if k not in P: P[k] = np.array(plano(g["lat"], g["lon"]))
        return k
    sel = []
    for w in V.values():
        t = w["tags"]
        if t.get("junction") == "roundabout":      # la rotonda entera es un vertice
            K = [pos(g) for g in w["geometry"]]; c = ("rot", w["id"]); P[c] = np.mean([P[k] for k in K[:-1]], 0); rot.add(c)
            for k in K: rep[k] = c
        elif t.get("ref") in REFS or t.get("name") in NOMBRES:
            if t.get("highway") not in ("track", "service", "footway", "path", "construction"): sel.append(w)
    A = defaultdict(dict)                          # vecino -> datos de la via
    for w in sel:
        K = [rep.get(k, k) for k in map(pos, w["geometry"])]; t = w["tags"]
        for a, b in zip(K, K[1:]):
            if a == b or not (dentro(P[a]) and dentro(P[b])): continue
            A[a][b] = A[b][a] = dict(ref=t.get("ref") or t.get("name"), via=w["id"], vel=t.get("maxspeed"), sent=t.get("oneway") == "yes", puente="bridge" in t)
    return P, A, rot

def contraer(P, A, rot):
    """Aristas entre vertices de grado distinto de 2."""
    nudo = {k for k in A if len(A[k]) != 2 or k in rot}
    E, visto = [], set()
    for a in nudo:
        for b in A[a]:
            if (a, b) in visto: continue
            c, L = [a, b], [A[a][b]]; visto.add((a, b))
            while c[-1] not in nudo:
                n = [k for k in A[c[-1]] if k != c[-2]][0]; L.append(A[c[-1]][n]); c.append(n)
            visto.add((c[-1], c[-2])); E.append((c, L))
    return nudo, E

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    P, A, rot = grafo(); nudo, E = contraer(P, A, rot)
    print(len(A), "puntos;", len(nudo), "nudos;", len(E), "aristas;", sum(k in A for k in rot), "rotondas")
    largo = lambda c: sum(np.hypot(*(P[a]-P[b])) for a, b in zip(c, c[1:]))
    for c, L in sorted(E, key=lambda e: largo(e[0])):
        if largo(c) > 25: print(f"{largo(c):6.0f}", L[0]["ref"], P[c[0]].round().astype(int).tolist(), P[c[-1]].round().astype(int).tolist(), len(A[c[0]]), len(A[c[-1]]), "R" if c[0] in rot else "", "R" if c[-1] in rot else "")
    fig, ax = plt.subplots(1, 2, figsize=(24, 17))
    for x, lim in zip(ax, ((VENTANA[0], VENTANA[2], VENTANA[3], VENTANA[1]), (-49950, -48250, 49250, 47950))):
        for c, L in E:
            q = np.array([P[k] for k in c]); x.plot(*q.T, lw=1.6); 
            if largo(c) > 120: x.text(*q[len(q)//2], L[len(L)//2]["ref"], fontsize=7, clip_on=True)
        for k in nudo:
            if k in A: x.plot(*P[k], "rs" if k in rot else "k.", ms=6)
        x.set_xlim(*lim[:2]); x.set_ylim(*lim[2:]); x.set_aspect("equal"); x.grid(alpha=.3)
    fig.tight_layout(); fig.savefig("salida/grafo.png", dpi=65)
