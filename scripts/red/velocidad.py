"""Limite real de cada tramo de la red y lo que necesita el juego. -> data/velocidades.json y docs/velocidades.md
Orden de las fuentes: senal confirmada en video (data/velocidades_senal.csv) > maxspeed de OSM > norma general (RGC, arts. 48 y 50).
Uso: python scripts/red/velocidad.py"""
import csv, json, os, sys
from collections import Counter
from itertools import groupby
import numpy as np
sys.path[:0] = ["scripts/red"]
from grafo import grafo
sys.stdout.reconfigure(encoding="utf-8")
URBANAS = {"calle", "Avenida Aragón", "Avenida Galán Bergua", "Ronda Belchite", "Ronda de Caspe", "Camino de la Vía"}

def norma(via): return (30, "norma: calle de un carril por sentido (RGC art. 50)") if via in URBANAS else (90, "norma: carretera convencional (RGC art. 48)")

def juego(real):
    """(limite coche, limite camion, regla del area). Sin area, el juego aplica 90/80 en Espana (def/country/spain/speed_limits.sii)."""
    return (90, 80, None) if real >= 90 else (real, min(real, 80), f"limit_{real}")

def tramos():
    P, A, _ = grafo(); por = {}
    for a in A:
        for b, w in A[a].items():
            if (P[a] < P[b]).any() or True: por.setdefault(w["ref"], []).append((*P[a], *P[b], int(w["vel"]) if (w["vel"] or "").isdigit() else 0))
    por = {k: np.array(v) for k, v in por.items()}
    fijas = {}
    if os.path.exists("data/velocidades_senal.csv"):
        for r in csv.DictReader(open("data/velocidades_senal.csv", encoding="utf-8")): fijas.setdefault((r["via"], r["de"], r["a"]), []).append((float(r["desde"]), float(r["hasta"]), int(r["limite"]), r["fuente"], r["sentido"]))
    S = []
    for e in json.load(open("salida/relieve.json", encoding="utf-8"))["enlaces"]:
        N = np.array(e["nodos"])[:, [0, 2]]; n = len(N)-1; v = []
        for i in range(n):
            p = (N[i]+N[i+1])/2; r = norma(e["via"])
            if e["via"] in por:
                s = por[e["via"]]; a, d = s[:, :2], s[:, 2:4]-s[:, :2]; t = np.clip(((p-a)*d).sum(1)/np.maximum((d**2).sum(1), 1e-9), 0, 1); k = np.hypot(*(a+d*t[:, None]-p).T).argmin()
                if s[k, 4]: r = (int(s[k, 4]), "OSM")
            for d, h, lim, f, s_ in fijas.get((e["via"], e["de"], e["a"]), []):
                if s_ == "ambos" and d <= (i+.5)/n < h: r = (lim, f)
            if r[0] > 90: r = (90, r[1]+f"; OSM dice {r[0]}, pero desde 2019 el maximo sin separacion fisica es 90")
            if e["de"] == "zaragoza" and r[0] <= 60: r = (90, "norma: aqui la real cruza un pueblo que aun no esta hecho; su limite se pondra con el pueblo")
            v.append(r)
        for i in range(1, n):                                          # un cambio que dura menos de 150 m de juego seria una senal detras de otra: sigue el anterior
            if v[i][0] != v[i-1][0]:
                k = next((j for j in range(i, n) if v[j][0] != v[i][0]), None)
                if k and sum(np.hypot(*(N[j+1]-N[j])) for j in range(i, k)) < 150: v[i:k] = [v[i-1]]*(k-i)
        i = 0; T = []
        for (lim, f), g in groupby(v): m = len(list(g)); T.append([i, i+m, lim, f]); i += m
        # un trozo suelto de menos de 60 m del juego no da tiempo a leer la senal: se une al vecino mas lento
        L = lambda t: np.hypot(*np.diff(N[t[0]:t[1]+1], axis=0).T).sum(); j = 0
        while len(T) > 1 and j < len(T):
            if L(T[j]) < 60:
                q = min([k for k in (j-1, j+1) if 0 <= k < len(T)], key=lambda k: T[k][2]); T[q][0] = min(T[q][0], T[j][0]); T[q][1] = max(T[q][1], T[j][1]); T.pop(j); j = 0
            else: j += 1
        for a, b, lim, f in T:
            c, k, regla = juego(lim); S.append(dict(via=e["via"], de=e["de"], a=e["a"], i0=a, i1=b, sentido="ambos", metros=round(float(L([a, b]))), real=lim, fuente=f, coche=c, camion=k, regla=regla))
        # limites de un solo sentido: van encima del general
        for d, h, lim, f, s_ in fijas.get((e["via"], e["de"], e["a"]), []):
            if s_ != "ambos": a, b = round(d*n), max(round(h*n), round(d*n)+2); c, k, regla = juego(lim); S.append(dict(via=e["via"], de=e["de"], a=e["a"], i0=a, i1=b, sentido=s_, metros=round(float(L([a, b]))), real=lim, fuente=f, coche=c, camion=k, regla=regla))
    return S

if __name__ == "__main__":
    S = tramos()
    # radares fijos que caen en la red (docs/radares.md); nodo mas cercano del tramo real y sentido que vigilan
    RAD = [dict(via="N-232", pk=137.82, de="tev7033", a="acceso_oeste", nodo=4, sentido="ida", limite=90), dict(via="N-232", pk=128.95, de="a2407_n232", a="n232_n211", nodo=2, sentido="ida", limite=90)]
    CIUDAD = json.load(open("data/salidas_ciudad.json", encoding="utf-8")); CALLES = json.load(open("salida/replica/red_ciudad.json", encoding="utf-8"))["vias"]
    json.dump(dict(tramos=S, radares=RAD, ciudad={k: 90 if CALLES[s["calle"]]["hw"] == "trunk" else 50 for k, s in CIUDAD.items()}), open("data/velocidades.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    for s in S: print(f"{s['via']:20} {s['de']:16} {s['a']:16} {s['i0']:3}-{s['i1']:3} {s['metros']:5} m  {s['real']:3}  {s['fuente'][:60]}")
    F = {}
    for t in S: F.setdefault((t["via"], t["real"], t["coche"], t["camion"], t["sentido"], t["fuente"]), []).append(t)
    with open("docs/velocidades.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("""# Velocidades de la v0.1

Lo escribe `scripts/red/velocidad.py`; no se edita a mano. `ba11 limites` lee el mapa ya generado y comprueba que límite real, límite del juego y señal son iguales en cada carretera y sentido.

- **Orden de las fuentes:** señal vista en vídeo, OpenStreetMap (© colaboradores de OpenStreetMap, ODbL), norma general.
- **Norma:** Reglamento General de Circulación, art. 48 (convencional: 90 coches, 80 camiones) y art. 50 (travesía 50, calle de un carril por sentido 30).
- **Coche y camión:** el juego ya limita a 80 los camiones en España. Donde el límite es menor de 90, el mapa lleva un área de velocidad que vale para todos: jugador, GPS y tráfico.
- **Sin confirmar en la zona:** todo lo que no sale de una señal vista.

| Vía | Límite real | Coche en el juego | Camión en el juego | Sentido | Metros de juego | Fuente |
|---|---|---|---|---|---|---|
""")
        for k in sorted(F, key=lambda k: (k[0], -k[1])): f.write(f"| {k[0]} | {k[1]} | {k[2]} | {k[3]} | {k[4]} | {sum(t['metros'] for t in F[k])} | {k[5]} |\n")
    print(Counter(s["real"] for s in S))
