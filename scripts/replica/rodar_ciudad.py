"""Teclas para conducir por calles de la ciudad 1:1 con el juego aislado abierto. Uso: rodar_ciudad.py segundos "texto del nombre,sentido unico 0/1,punto" ..."""
import sys, json, math
c = json.load(open("data/ciudad_1a1.json", encoding="utf-8")); g = math.radians(c["giro"]); C, S = math.cos(g), math.sin(g); R = json.load(open("salida/replica/red_ciudad.json", encoding="utf-8")); o = []
for a in sys.argv[2:]:
    nom, un, k = a.split(","); k = int(k); V = [v for v in R["vias"] if nom in v["n"] and (v["un"] > 0) == bool(int(un)) and len(v["p"]) > k+1]
    if not V: print("no hay calle", nom, file=sys.stderr); continue
    v = max(V, key=lambda v: len(v["p"])); p, d = v["p"][k], v["d"][k]; w = 0 if int(un) else v["o"]; x, y = p[0]+d[1]*w, p[1]-d[0]*w
    dx, dz = C*d[0]+S*d[1], S*d[0]-C*d[1]; o.append(f"N0:100 -:300 CONSOLA:100 -:400 T=goto_{C*x+S*y+c['x']:.1f};{p[2]-c['baja']+1.5:.1f};{S*x-C*y+c['z']:.1f};{math.atan2(-dx, -dz):.3f};0 ENTER:80 -:300 CONSOLA:100 -:2200 CTRLF9 -:1500 N1:100 F5:100 -:900 W:{int(float(sys.argv[1])*1000)} FOTO S:1800")
print(" ".join(o))
