"""Prueba de choque con el juego aislado abierto: pone el coche en la calle, de cara a una fachada, y acelera. Escribe los puntos para golpes.sh.
Uso: chocar.py [casos]   (saltos por el juego de cajas: siempre las mismas)"""
import json, math, sys, numpy as np
from scipy.spatial import cKDTree
c = json.load(open("data/ciudad_1a1.json", encoding="utf-8")); g = math.radians(c["giro"]); C, S = math.cos(g), math.sin(g)
M = json.load(open("salida/replica/cajas.json")); L = [(t, *x) for t, l in M.items() if t.startswith("alc_") and len(t) < 13 for x in l if x[5] > 7]; A = np.array([a[:2] for a in json.load(open("salida/replica/arboles.json"))["arboles"]])
R = json.load(open("salida/replica/red_ciudad.json", encoding="utf-8")); q = np.vstack([np.array(v["p"]) for v in R["vias"] if v["w"] > 6]); K, KA, KB = cKDTree(q[:, :2]), cKDTree(A), cKDTree([x[1:3] for x in L]); o = []
for t, x, y, z, dx, dy, l, al, gr in L[::2]:
    f = np.array([dy, -dx]); p = np.array([x, y])+f*11; d, i = K.query(p)
    if d > 1.5 or abs(q[i, 2]-(z-1)) > .5 or KA.query((p+(x, y))/2)[0] < 6.5 or KB.query(p)[0] < 8: continue
    o.append((t, p, -f, q[i, 2]))
for t, p, d, h in o[::max(1, len(o)//int((sys.argv+[4])[1]))][:int((sys.argv+[4])[1])]:
    dx, dz = C*d[0]+S*d[1], S*d[0]-C*d[1]; print(f"{C*p[0]+S*p[1]+c['x']:.1f};{h-c['baja']+1.5:.1f};{S*p[0]-C*p[1]+c['z']:.1f};{math.atan2(-dx, -dz):.3f}")
