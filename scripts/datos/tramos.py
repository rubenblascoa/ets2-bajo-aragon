"""Tramos de cada version: km reales, km de juego y choques entre carreteras. -> data/tramos.json, docs/tramos.csv"""
import csv, json, sys
import numpy as np
sys.path.insert(0, "scripts/datos")
from red import *
from tramos_geo import plano
sys.stdout.reconfigure(encoding="utf-8")
P.update({"Azaila": (41.2905, -.4877), "MotorLand": (41.0785, -.2005), "Estanca": (41.0575, -.1965), "Valderrobres": (40.8745, .1540)})
# version, nombre, puntos de paso, carreteras preferidas
T = [("v0.1", "N-232 norte: enlace Zaragoza - Híjar - Alcañiz", [(41.482, -.56), "Híjar", (41.0508, -.1655)], ["N-232"]),
 ("v0.1", "N-232 sur: Alcañiz - Monroyo - Morella - enlace costa", [(41.0508, -.1655), (41.0349, -.1182), "Monroyo", (40.5035, .3905)], ["N-232"]),
 ("v0.1", "N-211 este: Alcañiz - Caspe - enlace Lleida", [(41.0349, -.1182), "Caspe", (41.4675, .3290)], ["N-211"]),
 ("v0.1", "N-211 oeste: Alcañiz - Calanda - Alcorisa - Gargallo - enlace N-211", [(41.0508, -.1655), "Calanda", "Alcorisa", "Gargallo", (40.8437, -1.17)], ["N-211", "N-420"]),
 ("v0.1", "N-420: Valdealgorfa - Calaceite - enlace Tarragona", ["Valdealgorfa", (41.0163, .1886), (41.123, .985)], ["N-420", "N-232"]),
 ("v0.1", "A-226: Calanda - Mas de las Matas - Castellote - Cantavieja - enlace Teruel", ["Calanda", "Mas de las Matas", "Castellote", "Cantavieja", (40.39, -.975)], ["A-226"]),
 ("v0.3", "Alcañiz: travesía N-232a", [(41.0508, -.1655), (41.0519, -.1421), (41.0447, -.1307), (41.0349, -.1182)], ["N-232a"]),
 ("v0.3", "Alcañiz: travesía N-211a y puente", [(41.0519, -.1377), (41.0533, -.1261), (41.0553, -.1235)], ["N-211a"]),
 ("v0.4", "Accesos al circuito y a La Estanca", [(41.0508, -.1655), "MotorLand", "Estanca"], ["N-232", "A-2405"]),
 ("v0.4", "A-1409: Alcañiz - Castelserás", [(41.0447, -.1307), "Castelserás"], ["A-1409"]),
 ("v0.4", "TE-V-7032: Alcañiz - Valmuel - Puigmoreno", [(41.0519, -.1421), "Valmuel", "Puigmoreno"], ["TE-V-7032", "TE-V-7033"]),
 ("v0.6", "A-1702: Gargallo - Ejulve - Villarluengo - Cantavieja", ["Gargallo", "Ejulve", "Villarluengo", "Cantavieja"], ["A-1702"]),
 ("v0.6", "Desvío a Majalinos (A-2403)", ["Ejulve", (40.7519, -.5964)], ["A-2403"]),
 ("v0.7", "A-225: Alcorisa - Mas de las Matas - Aguaviva", ["Alcorisa", "Mas de las Matas", "Aguaviva"], ["A-225"]),
 ("v0.7", "A-223: Alcorisa - Andorra - Albalate - Híjar", ["Alcorisa", "Andorra", (41.1205, -.5110), "Híjar"], ["A-223", "A-224"]),
 ("v0.7", "A-1409: Castelserás - Torrecilla - La Codoñera - Belmonte", ["Castelserás", "Torrecilla de Alcañiz", "La Codoñera", "Belmonte de San José"], ["A-1409", "A-2407"]),
 ("v0.7", "A-1406/A-1409: Torrevelilla - La Cañada - La Ginebrosa - Aguaviva", ["La Codoñera", "Torrevelilla", "La Cañada de Verich", "La Ginebrosa", "Aguaviva"], ["A-1409", "A-1406"]),
 ("v0.7", "La Cerollera - N-232", ["La Cañada de Verich", "La Cerollera", "Monroyo"], ["A-1409"]),
 ("v0.7", "Foz-Calanda", ["Calanda", "Foz-Calanda"], []), ("v0.7", "Alcorisa - Berge - Molinos - Ejulve", ["Alcorisa", "Berge", "Molinos", "Ejulve"], []),
 ("v0.7", "Seno - Castellote", ["Molinos", "Seno", "Castellote"], []), ("v0.7", "Las Parras de Castellote", ["Aguaviva", "Las Parras de Castellote"], []),
 ("v0.7", "A-1407 / A-1408 completas", [], ["A-1407", "A-1408"])]
ENLACE = {"enlace Zaragoza": (-50243.4, 45960.7), "enlace Lleida": (-46398, 46402), "enlace Tarragona": (-44569.9, 48635.8), "enlace costa": (-47270.5, 51794.3), "enlace N-211": (-53416.6, 48598.5), "enlace Teruel": (-53035.1, 51331.2)}
def recorta(l, e):
    """Corta el trazado real donde pasa mas cerca del enlace; el ultimo trozo de juego es una union, no trazado real."""
    e = np.array(e); d = [np.hypot(*(np.array(plano(*p))-e)) for p in l]; i = int(np.argmin(d)) if d[0] > d[-1] else None
    return (l[:i+1], round(d[i])) if i is not None else (l[int(np.argmin(d)):], round(min(d)))
puentes_de_hueco(); componente(); usadas, R, pts, falta, REAL = set(), [], [], [], []
for v, n, w, r in T:
    nv = tot = 0; geo = []
    if not w:
        g = [x for x in V.values() if set(x["r"]) & set(r)]; c = [(a, b, dist(a, b)) for x in g for a, b in zip(x["p"], x["p"][1:])]; lineas = [x["p"] for x in g]
    else:
        nod = []
        for x in w:
            if isinstance(x, str) and x not in P: falta.append(x); nod = None; break
            q = P[x] if isinstance(x, str) else x; nod.append(cerca(*q))
        if not nod: continue
        lineas, c = [], []
        for a, b in zip(nod, nod[1:]):
            q = ruta(a, b, r or None)
            if not q: falta.append((n, a, b)); continue
            lineas.append(q[0])
        en = next((k for k in ENLACE if k in n), None)
        if en:
            k = min(range(len(lineas)), key=lambda k: min(np.hypot(*(np.array(plano(*p))-ENLACE[en])) for p in lineas[k][::5]))
            lineas[k], hueco = recorta(lineas[k], ENLACE[en]); print("  union con", en, hueco, "m de juego")
            lineas = lineas[k:] if k == 0 else lineas[:k+1]
        c = [(s, t, dist(s, t)) for l in lineas for s, t in zip(l, l[1:])]
    for a, b, d in c:
        tot += d; k = (min(a, b), max(a, b))
        if k not in usadas: usadas.add(k); nv += d
    REAL.append({"version": v, "nombre": n, "lineas": lineas})
    L = [np.array([plano(*p) for p in l]) for l in lineas]
    if w and en:
        e = np.array(ENLACE[en])
        if np.hypot(*(L[0][0]-e)) < np.hypot(*(L[-1][-1]-e)): L[0] = np.vstack([e, L[0]])
        else: L[-1] = np.vstack([L[-1], e])
    choque = m = 0
    for l in L:
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(l, axis=0).T))]; q = np.arange(0, s[-1], 10); m_ = np.c_[np.interp(q, s, l[:, 0]), np.interp(q, s, l[:, 1])]
        if len(pts) and len(m_):
            A = np.vstack(pts); ext = np.minimum(q, s[-1]-q) > 120
            for p_, e_ in zip(m_, ext):
                if e_ and 2 < np.hypot(*(A-p_).T).min() < 40: choque += 10
        m += s[-1]; geo.append(m_)
    pts += [g for g in geo if len(g)]
    R.append({"version": v, "nombre": n, "km_reales": round(tot, 1), "km_nuevos": round(nv, 1), "m_juego_nuevos": round(nv/J["escala"]*1000), "m_choque": choque, "lineas": [np.round(l, 1).tolist() for l in L]})
    print(v, n, "|", *[R[-1][k] for k in ("km_reales", "km_nuevos", "m_juego_nuevos", "m_choque")])
json.dump(R, open("data/tramos.json", "w", encoding="utf-8"), ensure_ascii=False)
with open("docs/tramos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); k = [c for c in R[0] if c != "lineas"]; w.writerow(k); w.writerows([[x[c] for c in k] for x in R])
json.dump(REAL, open("data/tramos_reales.json", "w", encoding="utf-8"), ensure_ascii=False)
print("sin resolver:", falta)
for v in sorted({x["version"] for x in R}): print(v, round(sum(x["km_nuevos"] for x in R if x["version"] == v), 1), "km reales;", round(sum(x["m_juego_nuevos"] for x in R if x["version"] == v)/1000, 1), "km de juego")
