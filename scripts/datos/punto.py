"""Pone el punto de salida de la prueba aislada en un punto de la red. Uso: punto.py <de> <a> <fraccion 0-1> [vuelta]"""
import json, math, subprocess, sys
de, a, f = sys.argv[1], sys.argv[2], float(sys.argv[3]); H = "C:/Users/Ruben/ets2-mcp/data"
e = next(e for e in json.load(open("salida/relieve.json", encoding="utf-8"))["enlaces"] if {de, a} == {e["de"], e["a"]})
if e["de"] != de: f = 1-f
i = min(int(f*(len(e["nodos"])-1)), len(e["nodos"])-2); t = f*(len(e["nodos"])-1)-i
x, y, z = [p+(q-p)*t for p, q in zip(e["nodos"][i], e["nodos"][i+1])]; d = e["rumbos"][i]; s = -1 if (e["de"] != de) != ("vuelta" in sys.argv) else 1
d = [s*v for v in d]; x, z = x-d[2]*1.8, z+d[0]*1.8            # carril derecho
subprocess.run([sys.executable, "scripts/datos/salida_europa.py", H+"/europe_original.mbd" if len(sys.argv) > 9 else sys.argv[-1] if sys.argv[-1].endswith(".mbd") else H+"/extracted/europe.mbd", H+"/ba11juego/Euro Truck Simulator 2/mod/user_map/map/europe.mbd", *map(str, (x, y+.6, z, math.degrees(math.atan2(-d[0], -d[2]))))], check=True)
