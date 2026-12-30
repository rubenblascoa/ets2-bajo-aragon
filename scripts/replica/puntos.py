"""Puntos de vista para mirar.sh a partir de sitios reales. Uso: python scripts/replica/puntos.py salida.txt "este,norte>este,norte[,alto[,cabeceo]]" ...   (metros desde la Plaza de España; mira del primero al segundo)
Con 'calle:Nombre:fraccion[:vuelta]' se pone en esa calle, en el sentido del dibujo."""
import json, math, sys
import numpy as np
sys.path[:0] = ["scripts/replica"]
from suelo_real import altura
C = json.load(open("data/ciudad_1a1.json", encoding="utf-8")); g = math.radians(C["giro"]); c, s = math.cos(g), math.sin(g); Z = np.load("salida/replica/alturas.npy"); V = None; O = []
def linea(p, q, alto=1.9, cab=-.04):
    d = (c*(q[0]-p[0])+s*(q[1]-p[1]), s*(q[0]-p[0])-c*(q[1]-p[1])); return f"{c*p[0]+s*p[1]+C['x']:.1f};{float(altura(Z, np.array([p], float))[0])-C['baja']+alto:.1f};{s*p[0]-c*p[1]+C['z']:.1f};{math.atan2(-d[0], -d[1]):.3f};{cab}"
for a in sys.argv[2:]:
    if a.startswith("calle:"):
        _, n, f, *r = a.split(":"); V = V or json.load(open("salida/replica/red_ciudad.json", encoding="utf-8"))["vias"]; v = max((v for v in V if v["n"] == n), key=lambda v: len(v["p"]), default=None)
        if v is None: sys.exit(f"no hay calle {n}: " + ", ".join(sorted({str(v['n']) for v in V if n.split()[-1].lower() in str(v['n']).lower()})))
        P = np.array(v["p"])[:, :2]; P = P[::-1] if r else P; k = min(int(float(f)*(len(P)-1)), len(P)-2); d = P[k+1]-P[k]; d = d/np.hypot(*d); p = P[k]+np.array([d[1], -d[0]])*min(1.7, v["w"]/5); O.append(linea(p, p+d*10))
    else: p, q = a.split(">"); q = [float(x) for x in q.split(",")]; O.append(linea([float(x) for x in p.split(",")], q[:2], *q[2:]))
open(sys.argv[1], "w", newline="\n").write("\n".join(O)+"\n"); print("\n".join(O))
