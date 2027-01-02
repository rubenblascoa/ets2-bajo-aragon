"""Color de cada zona en el mapa del juego, para ubicarse: las carreteras de Alcañiz de un color, las de MotorLand de otro... y su nombre al lado, letra a letra para que crezca con el zoom (pedido por Rubén, 2027-01-02).
El juego pinta todas las carreteras igual, asi que encima de cada una va una cinta de color (MapArea). Las que no son de ninguna zona (N-232, N-211...) se quedan como estan. -> data/zonas_mapa.json
Uso: python scripts/red/zonas.py   (despues de relieve.py y montar.py)"""
import json, sys
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path
from matplotlib.textpath import TextPath
from skimage.measure import approximate_polygon
sys.path[:0] = ["scripts/datos", "scripts/red"]; sys.stdout.reconfigure(encoding="utf-8")
from tramos_geo import CIU
_g = np.radians(CIU["giro"]); C, S = np.cos(_g), np.sin(_g); R = json.load(open("salida/relieve.json", encoding="utf-8")); PU = json.load(open("salida/silencio/pueblos.json", encoding="utf-8")); COL, O = [], []
NARANJA, ROJO, AZUL, VERDE, ROSA = (255, 170, 60), (240, 84, 74), (84, 176, 255), (130, 205, 100), (240, 130, 200)
def color(c): COL.append(c) if c not in COL else 0; return COL.index(c)
def cinta(zona, c, p, ancho):
    """Una carretera: los dos bordes de su eje, un cuadrilatero por tramo recto: el juego rellena por dentro cualquier forma que no sea convexa."""
    p = np.asarray(p, float); p = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .05]]
    if len(p) < 2: return
    p = approximate_polygon(p, 1.2); u = np.diff(p, axis=0); u /= np.hypot(*u.T)[:, None]; p[0] -= u[0]*ancho*.5; p[-1] += u[-1]*ancho*.5; t = np.vstack([u[:1], u[:-1]+u[1:], u[-1:]]); t /= np.hypot(*t.T)[:, None]+1e-9
    k = 1/np.clip((t*np.vstack([u[:1], u])).sum(1), .6, 1); n = np.stack([-t[:, 1], t[:, 0]], 1)*(ancho/2*k)[:, None]
    for i in range(len(p)-1): a, b = p[i:i+2], n[i:i+2]; O.append(dict(zona=zona, color=color(c), puntos=np.vstack([a+b, (a-b)[::-1]]).round(2).tolist()))
def red(f): return json.load(open(f"{f}/red_ciudad.json", encoding="utf-8"))
def juego(p): p = np.asarray(p, float); return np.stack([C*p[:, 0]+S*p[:, 1]+CIU["x"], S*p[:, 0]-C*p[:, 1]+CIU["z"]], 1)
def hermite(c): t = np.linspace(0, 1, 7)[:, None]; a, b, da, db = (np.array(c[k])[:2] for k in ("p", "q", "dp", "dq")); return (2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*c["L"]*da+(-2*t**3+3*t**2)*b+(t**3-t**2)*c["L"]*db
for f, n in (("salida/replica", "Alcañiz"), ("salida/circuito", None)):
    J = red(f); X = [(juego(v["p"]), 11.) for v in J["vias"]]+[(juego(hermite(c)), 8.) for z in J["piezas"] for c in z["curvas"]]      # calles y el paso por cada cruce
    for p, a in X: lago = n is None and p[:, 0].mean() > -51000 and p[:, 1].mean() > 48650; cinta(n or ("La Estanca" if lago else "MotorLand"), NARANJA if n else AZUL if lago else ROJO, p, a)
def linea(e): N = np.array(e["nodos"])[:, [0, 2]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(N, axis=0).T))]; return lambda a, b: (lambda t: np.stack([np.interp(t, s, N[:, 0]), np.interp(t, s, N[:, 1])], 1))(np.arange(a, b+1, 3.)), s[-1]
for e in R["enlaces"]:
    if e["via"] in ("A-1702", "A-2403"):
        f, L = linea(e); T = sorted((v["sitio"][1], v["sitio"][1]+v["sitio"][2]) for k, v in PU.items() if e["via"] == "A-1702" and (k == "gar") == (e["de"] == "gargallo")); x = 0.
        for a, b in T: cinta("Ruta del Silencio", VERDE, f(x, a), 15.); cinta("pueblo", ROSA, f(a, min(b, L)), 15.); x = b
        cinta("Ruta del Silencio", VERDE, f(x, L), 15.)
carreteras = len(O)
def cruz(a, b, c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def convexas(P):
    """Parte un contorno en trozos convexos: triangulos por las orejas y luego se juntan los que se dejan."""
    V = [tuple(q) for q in (P if area(P) > 0 else P[::-1])]; I = list(range(len(V))); T = []
    while len(I) > 3:
        for k in range(len(I)):
            a, b, c = I[k-1], I[k], I[(k+1) % len(I)]; A, B, D = V[a], V[b], V[c]
            if cruz(A, B, D) > 1e-9 and not any(cruz(A, B, V[q]) >= 0 and cruz(B, D, V[q]) >= 0 and cruz(D, A, V[q]) >= 0 for q in I if V[q] not in (A, B, D)): T.append([a, b, c]); del I[k]; break
        else: del I[min(range(len(I)), key=lambda k: abs(cruz(V[I[k-1]], V[I[k]], V[I[(k+1) % len(I)]])))]
    T.append(I); hecho = True
    while hecho:
        hecho = False
        for x in range(len(T)):
            for y in range(x+1, len(T)):
                for k in range(len(T[x])):
                    a, b = T[x][k], T[x][(k+1) % len(T[x])]
                    if any(T[y][q] == b and T[y][(q+1) % len(T[y])] == a for q in range(len(T[y]))):
                        q = T[y].index(b); N = T[x][k+1:]+T[x][:k+1]; M = T[y][q:]+T[y][:q]; J = N+M[2:] if M[1] == a else None      # N va de b a a; M sigue de a a b
                        if J and len(set(J)) == len(J) and all(cruz(V[J[w-2]], V[J[w-1]], V[J[w]]) > -1e-9 for w in range(len(J))): T[x] = J; del T[y]; hecho = True; break
                if hecho: break
            if hecho: break
    return [np.array([V[q] for q in t]) for t in T]
GIRO = np.radians(11.); CG, SG = np.cos(GIRO), np.sin(GIRO)           # el mapa del juego va girado respecto a sus coordenadas: medido en una captura
def abre(P, H):
    """Une un hueco (la O, la A) al contorno por un corte fino: el juego solo entiende contornos de una pieza."""
    a, b = np.unravel_index(np.hypot(*(P[:, None]-H[None]).transpose(2, 0, 1)).argmin(), (len(P), len(H))); H = np.roll(H, -b, 0); return np.vstack([P[:a+1], H, H[:1]+.3, P[a:a+1]+.3, P[a+1:]])
U = {k: np.vstack([c["p"] for c in v["casas"]])*(1, -1) for k, v in PU.items()}; junto = lambda k: (U[k][:, 0].max()+45, U[k][:, 1].mean())
#         texto           x, z (centro; o borde izquierdo)  alto  color  centrado
NOMBRES = [("ALCAÑIZ", -48420, 46420, 200, NARANJA, 1), ("MOTORLAND", -52840, 48760, 110, ROJO, 1), ("ARAGÓN", -52840, 48915, 110, ROJO, 1), ("LA", -50600, 49125, 40, AZUL, 1), ("ESTANCA", -50590, 49180, 40, AZUL, 1), ("RUTA DEL", -51780, 50420, 130, VERDE, 1), ("SILENCIO", -51780, 50600, 130, VERDE, 1),
           ("GARGALLO", junto("gar")[0]+65, junto("gar")[1], 60, ROSA, 0), ("EJULVE", *junto("eju"), 60, ROSA, 0), ("VILLARLUENGO", *junto("vil"), 60, ROSA, 0), ("ÓRGANOS DE MONTORO", -50790, 50250, 42, VERDE, 0), ("LAS HORCAS", -47560, 49420, 70, (225, 225, 220), 0)]
area = lambda q: np.dot(q[:, 0], np.roll(q[:, 1], -1))-np.dot(q[:, 1], np.roll(q[:, 0], -1))
for t, x, z, h, c, centro in NOMBRES:
    E = h/73.; L = [approximate_polygon(np.asarray(q), 2.)[:-1] for q in TextPath((0, 0), t, size=100, prop=FontProperties(family="DejaVu Sans", weight="bold")).to_polygons(closed_only=True)]; L = [q for q in L if len(q) > 2]; an = np.vstack(L)[:, 0].max(); L.sort(key=lambda q: -abs(area(q))); F = []
    for q in L:
        d = next((f for f in F if Path(f[0]).contains_points(q).all()), None)
        if d is None: F.append([q])
        else: d.append(q)
    for f in F:
        P = f[0]
        for H in f[1:]: P = abre(P, H)
        for q in convexas(P): u, v = (q[:, 0]-an/2*centro)*E, -(q[:, 1]-36.5)*E; O.append(dict(zona=t, color=color(c), puntos=np.c_[x+u*CG-v*SG, z+u*SG+v*CG].round(2).tolist()))
for o in O: o["puntos"] = [list(q) for q in dict.fromkeys(map(tuple, o["puntos"]))]      # dos nodos en el mismo sitio darian el mismo identificador
O = [o for o in O if len(o["puntos"]) > 2]
json.dump(dict(colores=COL, zonas=O), open("data/zonas_mapa.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print(carreteras, "cintas y", len(O)-carreteras, "trozos de letra;", sum(len(o["puntos"]) for o in O), "puntos")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
f, a = plt.subplots(figsize=(13, 12), facecolor="#202428"); [a.plot(*np.array(e["nodos"])[:, [0, 2]].T, c=".5", lw=1.5) for e in R["enlaces"]]; [a.fill(*np.array(o["puntos"]).T, fc=np.array(COL[o["color"]])/255) for o in O]; a.set_aspect("equal"); a.invert_yaxis(); a.axis("off"); f.tight_layout(); f.savefig("salida/zonas.png", dpi=75)
