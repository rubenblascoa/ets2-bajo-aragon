"""Red de MotorLand para el GPS: rotondas, carretera que rodea el circuito, paddock y pista. -> salida/circuito/red_ciudad.json y data/salida_circuito.json
Mismo generador que las calles de Alcañiz (scripts/replica/red_ciudad.py) con otro grafo. La pista va en su sentido real y sin trafico. Uso: python scripts/circuito/red_circuito.py"""
import collections, json, sys
import numpy as np
sys.path[:0] = ["scripts/circuito", "scripts/replica"]; import base as b
import suelo_real as S, red_ciudad as RC, types
RC.RANGO.update(raceway=5.5, service=9); RC.en_via = lambda q: []; RC.centra = lambda q: q; RC.ISLETA[:] = [95., 95.]
UNE = [((-5766, 3111), (-5736, 3148)), ((-5524, 2908), (-5559, 2861)), ((-5306, 2958), (-5308, 2951)), ((-5654, 3241), (-5661, 3234))]      # lo que OSM deja sin unir: dos pasos por la explanada del paddock y las dos puertas de la calle de boxes
CABOS = {55805765, 55805766, 55801974, 55801975, 1560637201, 1560637202, 55606514, 55805761}      # la TE-V-7033 sigue fuera del mapa: la boca se ve, pero no se circula
def circulo(Q): A = np.c_[2*Q, np.ones(len(Q))]; x = np.linalg.lstsq(A, (Q**2).sum(1), rcond=None)[0]; return x[:2], float(np.sqrt(x[2]+x[:2]@x[:2]))
def grafo():
    P, A, rot, usa = {}, collections.defaultdict(dict), [], {v[0] for v in b.VIALES}; kar = lambda p: p[0]-b.T[0] > -5000 and p[1]-b.T[1] > 2560 and np.hypot(*(p-b.T-b._a)) > 400
    for w in b.E:
        t = w["tags"]; hw = t.get("highway")
        if w["type"] != "way" or hw not in ("raceway", "service", "tertiary", "unclassified") or w["id"] in CABOS or t.get("service") == "parking_aisle": continue
        q = [b.ll(g) for g in w["geometry"]]; K = [(round(g["lat"], 7), round(g["lon"], 7)) for g in w["geometry"]]
        if hw == "raceway" and t.get("sport") == "karting" or hw != "raceway" and w["id"] not in usa or any(kar(p) for p in q): continue
        P.update(zip(K, q))
        if t.get("junction") == "roundabout": rot.append((K, np.array(q))); continue
        un = 1 if hw == "raceway" else {"yes": 1, "-1": -1}.get(t.get("oneway"), 0); d = dict(hw=hw, n="", w=8. if hw == "tertiary" else 6.6, ca=0)
        for x, y in zip(K, K[1:]):
            fx, fy = b.ESTE(P[x]), b.ESTE(P[y])
            if x == y or fx and fy: continue
            if fx != fy: i, o = (y, x) if fx else (x, y); v = P[o]-P[i]; c = ("borde", *i, *o); P[c] = P[i]+v*(b.CORTE-P[i][0])/v[0]; x, y = (c, y) if fx else (x, c)
            A[x][y] = (un, d); A[y][x] = (-un, d)
    V = {k: p for k, p in P.items() if k in A}; VK = list(V); VQ = np.array([V[k] for k in VK])
    for x, y in UNE:
        i, j = [VK[int(np.hypot(*(VQ-b.T-p).T).argmin())] for p in (x, y)]; assert max(np.hypot(*(P[i]-b.T-x)), np.hypot(*(P[j]-b.T-y))) < 2, (x, y); A[i][j] = A[j][i] = (0, dict(hw="service", n="", w=6.6, ca=0))
    gr = []                                                          # una rotonda puede venir en varios trozos
    for K, q in rot:
        c = q.mean(0); g = next((g for g in gr if np.hypot(*(g[1][0]-q[0])) < 90), None)
        if g: g[0].extend(K); g[1] = np.vstack([g[1], q])
        else: gr.append([list(K), q])
    an = [circulo(q) for _, q in gr]; de = {k: ("rot", i) for i, (K, _) in enumerate(gr) for k in K}; f = lambda k: de.get(k, k); P.update({("rot", i): c for i, (c, _) in enumerate(an)})
    while True:                                                      # fuera los cabos cortos sin salida
        g = collections.Counter()
        for x in A:
            for y in A[x]: g[f(x)] += 1
        corto = []
        for x in A:
            if g[f(x)] == 1 and x[0] != "borde":
                L, a, r, c = 0, None, x, [x]
                while True:
                    s = [y for y in A[r] if y != a]
                    if not s: break
                    L += np.hypot(*(P[s[0]]-P[r])); a, r = r, s[0]; c.append(r)
                    if g[f(r)] != 2: break
                if L < 45: corto.append(c)
        if not corto: break
        for c in corto:
            for x, y in zip(c, c[1:]): A[x].pop(y, None); A[y].pop(x, None)
    V = collections.defaultdict(set)
    for x in A:
        for y in A[x]: V[f(x)].add(f(y)); V[f(y)].add(f(x))
    sur = min((k for k in V if k[0] != "borde" and len(V[k]) == 1 and np.hypot(*(P[k]-b.T-b._a)) < 400), key=lambda k: P[k][1]); p = [max((k for k in V if k[0] == "borde"), key=lambda k: P[k][1]), sur]; v = set(p)      # las dos entradas: la de MotorLand y la de La Estanca
    while p:
        for y in V[p.pop()]-v: v.add(y); p.append(y)
    print("nudos que no llegan a la entrada:", len(set(V)-v)); B = collections.defaultdict(list)
    for x in A:
        for y, (un, d) in A[x].items():
            if f(x) != f(y) and f(x) in v: B[f(x)].append((y, f(y), x, un, d))
    return P, B, an
if __name__ == "__main__":
    S.e = types.SimpleNamespace(X0=b.X0); Z = np.load(f"{b.SAL}/alturas.npy"); R = RC.montar(Z, grafo(), "mlx_")
    for v in R["vias"]: h = np.array(v["p"]); g = np.abs(np.diff(h[:, 2]))/np.hypot(*np.diff(h[:, :2], axis=0).T); v["cuesta"] = round(float(g.max()), 3)
    print("cuesta maxima:", sorted(((v["cuesta"], v["hw"], (np.array(v["p"][0][:2])-b.T).round().tolist()) for v in R["vias"]), reverse=True)[:6])
    c = [(i, k) for i, v in enumerate(R["vias"]) for k in "ab" if v[k] is None]; p = lambda c: np.array(R["vias"][c[0]]["p"][0 if c[1] == "a" else -1]); o = lambda d: np.array([b.CO*d[0]+b.SE*d[1], b.SE*d[0]-b.CO*d[1]]); SA = {}
    for n, es in (("s_motorland", lambda q: abs(q[0]-b.CORTE) < 3 and q[1]-b.T[1] > 3600), ("s_estanca", lambda q: np.hypot(*(q[:2]-b.T-b._a)) < 400)):
        i, k = next(x for x in c if es(p(x))); d = np.array(R["vias"][i]["d"][0 if k == "a" else -1])*(-1 if k == "a" else 1)
        SA[n] = dict(calle=i, punta=k, p=b.juego(p((i, k))[:2]).round(3).tolist(), fuera=o(d).round(6).tolist(), alt=round(float(p((i, k))[2]), 3))
    json.dump(SA, open("data/salida_circuito.json", "w"), indent=1)
    json.dump(R, open(f"{b.SAL}/red_ciudad.json", "w", encoding="utf-8"), ensure_ascii=False); json.dump([({"tertiary": 50}.get(v["hw"], 30) if np.hypot(*(np.array(v["p"][0][:2])-b.T-b._a)) < 400 else {"tertiary": 80}.get(v["hw"], 30)) for v in R["vias"]], open(f"{b.SAL}/limites.json", "w"))
    print("finales sueltos:", [(p(x)[:2]-b.T).round().tolist() for x in c]); print(open("data/salida_circuito.json").read())
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1600, 1792), "white"); D = ImageDraw.Draw(im); f = lambda q: [tuple(((np.array(x[:2])-b.X0)*(.5, -.5)+(0, 1792)).tolist()) for x in q]
    [D.line(f(v["p"]), fill={"raceway": "black", "service": "blue"}.get(v["hw"], "red"), width=3) for v in R["vias"]]; [D.line(f([c["p"], c["q"]]), fill="orange", width=2) for z in R["piezas"] for c in z["curvas"]]; im.save("salida/circ_red.png")
