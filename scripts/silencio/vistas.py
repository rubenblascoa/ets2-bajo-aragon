"""Puntos de vista de la Ruta del Silencio para mirar.sh. Uso: python scripts/silencio/vistas.py salida.txt "via:de:a:metros[:v][,alto[,cabeceo[,giro]]]" ...
metros: a lo largo del tramo; v: en sentido contrario; alto: del ojo sobre la calzada; giro: grados a la izquierda. Con "xz:x,z>x,z,alto,cabeceo", en metros del juego."""
import json, math, sys
import numpy as np
R = json.load(open("salida/relieve.json", encoding="utf-8")); O = []
for a in sys.argv[2:]:
    if a.startswith("xz:"):
        sys.path[:0] = ["scripts/red"]; from huecos import suelo
        p, q = (list(map(float, t.split(","))) for t in a[3:].split(">")); y = float(suelo(np.array([[p[0], 0, p[1]]]))[0]); O.append(f"{p[0]:.1f};{y+(q[2] if len(q) > 2 else 2):.1f};{p[1]:.1f};{math.atan2(p[0]-q[0], p[1]-q[1]):.3f};{q[3] if len(q) > 3 else -.04}"); continue
    b, *r = a.split(","); via, de, a_, m, *v = b.split(":"); alto, cab, giro = [float(x) for x in r]+[1.9, -.04, 0][len(r):]
    e = next(e for e in R["enlaces"] if e["via"] == via and {e["de"], e["a"]} == {de, a_}); N = np.array(e["nodos"], float); N = N if e["de"] == de else N[::-1]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(N[:, [0, 2]], axis=0).T))]
    f = lambda t: np.array([np.interp(t, s, N[:, i]) for i in range(3)]); p = f(float(m)); d = f(float(m)+4)-f(float(m)-4); d = (-d if v else d)/np.hypot(d[0], d[2]); p += np.array([-d[2], 0, d[0]])*1.7
    O.append(f"{p[0]:.1f};{p[1]+alto:.1f};{p[2]:.1f};{math.atan2(-d[0], -d[2])+math.radians(giro):.3f};{cab}")
open(sys.argv[1], "w", newline="\n").write("\n".join(O)+"\n"); print("\n".join(O))
