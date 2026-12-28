"""Red real de carreteras como grafo: km por carretera y rutas mas cortas. Uso: python scripts/datos/red.py"""
import heapq, json, math, re, sys
from collections import defaultdict
sys.path.insert(0, "scripts/datos")
from geo import geodesica
from tramos_geo import J, juego
def dist(p, q):
    m = math.radians((p[0]+q[0])/2); return math.hypot((p[0]-q[0])*111.045, (p[1]-q[1])*111.32*math.cos(m)*1.0011)
V = {}
for f in ("carreteras", "enlaces_sin_ref", "salidas", "alcaniz_vias"):
    for w in json.load(open(f"data/osm/{f}.json", encoding="utf-8"))["elements"]:
        if "geometry" in w and w["tags"].get("highway") not in ("track", "path", "footway"): V.setdefault(w["id"], w)
G = defaultdict(list)
for i, w in V.items():
    p = [(round(q["lat"], 5), round(q["lon"], 5)) for q in w["geometry"]]; w["p"] = p
    r = w["tags"].get("ref", "").replace(" ", "").split(";"); w["r"] = r
    for a, b in zip(p, p[1:]):
        if a != b: d = dist(a, b); G[a].append((b, d, i)); G[b].append((a, d, i))
PRINCIPAL = set()
def componente():
    """Nodos unidos a la N-232: asi no se elige un punto de un camino suelto."""
    a = next(w["p"][0] for w in V.values() if "N-232" in w["r"]); PRINCIPAL.add(a); q = [a]
    while q:
        for v, _, _ in G[q.pop()]:
            if v not in PRINCIPAL: PRINCIPAL.add(v); q.append(v)
def cerca(la, lo, ref=None):
    return min((n for w in V.values() if ref is None or ref in w["r"] for n in w["p"] if not PRINCIPAL or n in PRINCIPAL), key=lambda n: dist(n, (la, lo)))
def ruta(a, b, solo=None, penal=1.15):
    """Mas corta de a hasta b; las que no llevan ninguna referencia de 'solo' cuestan mas."""
    D, P, Q = {a: 0}, {}, [(0, a)]
    while Q:
        d, u = heapq.heappop(Q)
        if u == b: break
        if d > D[u]: continue
        for v, l, i in G[u]:
            e = d + l*(1 if solo is None or set(V[i]["r"]) & set(solo) else 30)
            if e < D.get(v, 1e18): D[v] = e; P[v] = (u, l, i); heapq.heappush(Q, (e, v))
    if b not in P: return None
    c, km, refs = [b], 0, defaultdict(float)
    while c[-1] != a: u, l, i = P[c[-1]]; c.append(u); km += l; refs[V[i]["r"][0] or "sin n.º"] += l
    return c[::-1], km, dict(sorted(refs.items(), key=lambda x: -x[1]))
P = {x["tags"]["name"].split(" / ")[0]: (x["lat"], x["lon"]) for x in json.load(open("data/osm/pueblos.json", encoding="utf-8"))["elements"] if "lat" in x}
def puentes_de_hueco(maximo=1.6):
    """Une finales sueltos cercanos: rotondas y travesias que en la descarga no llevan el numero de la carretera."""
    f = [n for n, a in G.items() if len({v for v, _, _ in a}) == 1]; n = 0
    c = defaultdict(list)
    for p in f: c[(round(p[0]*50), round(p[1]*50))].append(p)
    V[0] = {"tags": {}, "r": ["hueco"], "p": []}
    for p in f:
        for i in (-2, -1, 0, 1, 2):
            for j in (-2, -1, 0, 1, 2):
                for q in c.get((round(p[0]*50)+i, round(p[1]*50)+j), ()):
                    if p < q and dist(p, q) < maximo: d = dist(p, q)*1.2; G[p].append((q, d, 0)); G[q].append((p, d, 0)); n += 1
    return n
