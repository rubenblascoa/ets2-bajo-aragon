"""Trazado de la N-232 a la escala del juego, desde la autovia cortada de Zaragoza hasta Alcaniz.
Uso: python scripts/datos/ruta_escala.py salida.json"""
import heapq, json, math, sys
import numpy as np

C = json.load(open("data/escala_juego.json"))
K = math.cos(math.radians(41))
def T(la, lo):
    x, z = lo * 111.32 * K, -la * 111.2
    return C["a"] * x - C["b"] * z + C["tx"], C["a"] * z + C["b"] * x + C["tz"]

CORTE = np.array([-50243.39, 45960.73]); G = math.radians(-131.3)     # nodo final de la autovia del juego y su rumbo
D = np.array([-math.sin(G), -math.cos(G)])
RECTA = 180                                                            # 120 m de autovia y 60 m de la pieza de union
g, pos = {}, {}
for w in json.load(open("data/osm/carreteras.json", encoding="utf-8"))["elements"]:
    if "geometry" not in w or "N-232" not in w.get("tags", {}).get("ref", ""): continue
    q = [(round(p["lat"], 6), round(p["lon"], 6)) for p in w["geometry"]]
    for p in q: pos[p] = np.array(T(*p))
    for a, b in zip(q, q[1:]):
        d = float(np.linalg.norm(pos[a] - pos[b])); g.setdefault(a, []).append((b, d)); g.setdefault(b, []).append((a, d))
alca = np.array(T(41.051, -.1335))
ini = max(pos, key=lambda p: p[0])                                     # extremo norte de la N-232 descargada
dist, ant, cola = {ini: 0}, {}, [(0, ini)]
while cola:
    d, a = heapq.heappop(cola)
    if d > dist[a]: continue
    for b, e in g[a]:
        if d + e < dist.get(b, 1e9): dist[b] = d + e; ant[b] = a; heapq.heappush(cola, (d + e, b))
fin = min(dist, key=lambda p: np.linalg.norm(pos[p] - alca))
via = [fin]
while via[-1] != ini: via.append(ant[via[-1]])
real = np.array([pos[p] for p in via[::-1]])

# enlace: curva suave desde el final de la recta hasta el inicio de la N-232 (este trozo no es trazado real)
p0 = CORTE + D * RECTA; p1 = real[0]; L = np.linalg.norm(p1 - p0)
s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(real, axis=0), axis=1))]
t1 = np.array([np.interp(150, s, real[:, i]) for i in (0, 1)]) - p1; t1 /= np.linalg.norm(t1)
t = np.linspace(0, 1, 60)[:, None]
enl = (2*t**3-3*t**2+1)*p0 + (t**3-2*t**2+t)*D*L + (-2*t**3+3*t**2)*p1 + (t**3-t**2)*t1*L
p = np.vstack([enl[:-1], real])
def paso(p, m):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    u = np.linspace(0, s[-1], max(2, round(s[-1] / m)) + 1)
    return np.c_[np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])]
def radio(p):
    q = paso(p, 40); a, b, c = q[:-2], q[1:-1], q[2:]
    ar = np.abs((b-a)[:, 0]*(c-a)[:, 1] - (b-a)[:, 1]*(c-a)[:, 0]) / 2
    return float((np.linalg.norm(a-b, axis=1)*np.linalg.norm(b-c, axis=1)*np.linalg.norm(a-c, axis=1) / np.maximum(4*ar, 1e-6)).min())
p = paso(p, 10); bruto = p.copy()
for sig in range(2, 40):                                               # a 1:20 las curvas quedan muy cerradas: se suaviza lo justo
    n = 3 * sig; k = np.exp(-np.arange(-n, n + 1)**2 / (2 * sig**2)); k /= k.sum()
    e = np.vstack([2*bruto[0] - bruto[n:0:-1], bruto, 2*bruto[-1] - bruto[-2:-n-2:-1]])
    p = np.c_[np.convolve(e[:, 0], k, "valid"), np.convolve(e[:, 1], k, "valid")]
    if radio(p) >= 150: break
desv = max(float(np.linalg.norm(bruto - q, axis=1).min()) for q in p)
n = paso(p, 80)
json.dump({"corte": CORTE.tolist(), "recta": RECTA, "nodos": n.tolist(), "alcaniz": alca.tolist()}, open(sys.argv[1], "w"))
print(f"{len(n)} nodos; {np.linalg.norm(np.diff(n,axis=0),axis=1).sum():.0f} m de juego; real N-232 {dist[fin]/1000*C['escala']:.1f} km; radio minimo {radio(p):.0f} m; suavizado {sig*10} m; desvio maximo {desv:.0f} m; final a {np.linalg.norm(n[-1]-alca):.0f} m del centro de Alcaniz; z max {n[:,1].max():.0f}")
