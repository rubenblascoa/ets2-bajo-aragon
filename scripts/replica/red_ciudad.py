"""Red de calles de Alcañiz a 1:1 para el GPS y el trafico: cruces y rotondas como piezas propias, y calles entre ellos. -> salida/replica/red_ciudad.json
Metros desde la Plaza de España (x este, y norte, z alto). Uso: python scripts/replica/red_ciudad.py [radio]"""
import sys, json, itertools, collections, numpy as np
from scipy.optimize import linear_sum_assignment
sys.path[:0] = ["scripts/replica"]; import escena as e; from suelo_real import altura; from puentes import en_via
TIPOS = "trunk trunk_link secondary secondary_link tertiary tertiary_link unclassified residential living_street".split(); RANGO = {t: i for i, t in enumerate(TIPOS)}
R = float(sys.argv[1]) if len(sys.argv) > 1 else 1300.; JUNTA, BOCA = 13., 8.
ISLETA = [60., 45.]                                                    # ramales que entran y salen de una rotonda por la misma calle: hasta aqui son una sola boca
u = lambda v: v/(np.hypot(*v)+1e-9)
def largo(q): return float(np.hypot(*np.diff(q, axis=0).T).sum())
def corta(q, a, b):
    """Trozo de la linea entre las distancias a y b."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; m = (s > a+.3) & (s < b-.3); f = lambda t: np.array([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]); return np.vstack([f(a), q[m], f(b)])
def grafo():
    P, A, rot = {}, collections.defaultdict(list), {}
    for w in e.J("data/osm/alcaniz_vias.json"):
        t = w["tags"]; hw = t.get("highway")
        if "geometry" not in w or hw not in RANGO or t.get("tunnel"): continue
        K = [(round(g["lat"], 7), round(g["lon"], 7)) for g in w["geometry"]]
        for k, g in zip(K, w["geometry"]): P[k] = e.ll(g["lat"], g["lon"])
        if t.get("junction") == "roundabout": [rot.setdefault(k, True) for k in K]; continue
        un = {"yes": 1, "-1": -1}.get(t.get("oneway"), 0); ca = int(float((t.get("lanes") or "0").split(";")[0])); w_ = e.ANCHOS[w["id"]]
        for a, b in zip(K, K[1:]):
            fa, fb = e.rad(P[a]) >= R, e.rad(P[b]) >= R
            if a != b and fa != fb:                                  # tramo que sale de la ciudad: se corta justo en el borde
                i, o = (P[b], P[a]) if fa else (P[a], P[b]); v = o-i; t0, t1 = 0., 1.
                for _ in range(40): tm = (t0+t1)/2; t0, t1 = (tm, t1) if e.rad(i+v*tm) < R else (t0, tm)
                c = ("borde", *(a if fa else b), *(b if fa else a)); P[c] = i+v*t0
                a, b, fa, fb = (c, b, False, False) if fa else (a, c, False, False)
            if a != b and not fa and not fb: d = dict(hw=hw, n=t.get("name", ""), w=w_, ca=ca); A[a].append((b, un, d)); A[b].append((a, -un, d))
    # cada rotonda, un solo nudo
    an = e.anillos(); de = {}
    for k in rot:
        d = [abs(np.hypot(*(P[k]-c))-r) for c, r in an]
        if d and min(d) < 6: de[k] = ("rot", int(np.argmin(d)))
    for i, (c, r) in enumerate(an): P["rot", i] = c
    f = lambda k: de.get(k, k); B = collections.defaultdict(list)
    for a, L in A.items():
        for b, un, d in L:
            if f(a) != f(b): B[f(a)].append((b, f(b), a, un, d))
    return P, B, an
def tramos(P, B):
    nudo = {k for k in B if len(B[k]) != 2 or k[0] == "rot" or B[k][0][3] != -B[k][1][3]}; E, visto = [], set()
    for a in sorted(nudo, key=str):                                 # siempre en el mismo orden: si no, las calles cambian de sentido de una vez a otra
        for i, x in enumerate(B[a]):
            if (a, x[2], x[0]) in visto: continue
            q, un, d, m, ant, pto = [P[x[2]]], x[3], x[4], [x[4]["w"]], x[2], x; visto.add((a, x[2], x[0]))
            while True:
                b = pto[1]; q.append(P[pto[0]]); m.append(pto[4]["w"])
                if b in nudo: visto.add((b, pto[0], ant)); break
                sig = [y for y in B[b] if y[0] != ant]
                if not sig: break
                ant, pto = pto[0], sig[0]
            E.append(dict(a=a, b=b, q=np.array(q), un=un, w=float(np.median(m)), hw=d["hw"], n=d["n"], ca=d["ca"]))
    for x in E:                                                     # las de sentido unico, dibujadas en su sentido
        if x["un"] < 0: x.update(a=x["b"], b=x["a"], q=x["q"][::-1], un=1)
    return nudo, E
def centra(q):
    """Aparta la linea de las fachadas cercanas (hasta 1,6 m) y la deja en medio del hueco."""
    g = np.gradient(q, axis=0); g /= np.hypot(*g.T)[:, None]+1e-9; n = np.column_stack([-g[:, 1], g[:, 0]]); r = np.arange(0, 6.1, .25); D = []
    for s in (1, -1): X = np.clip(e.px((q[:, None]+n[:, None]*s*r[None, :, None]).reshape(-1, 2), .5), 0, (2*e.LX-1, 2*e.LY-1)).astype(int); h = e.EDI[X[:, 1], X[:, 0]].reshape(len(q), -1) > 0; D.append(np.where(h.any(1), r[h.argmax(1)], 6.))
    a, b = D; m = np.where(np.minimum(a, b) < 3.2, np.clip((a-b)/2, -1.6, 1.6), 0.); m = e.nd.gaussian_filter1d(m, 1.5, mode="nearest"); return q+n*m[:, None]
def curva(p, dp, q, dq, n=17):
    """Curva entre dos puntos con sus rumbos, como la traza el juego (cubica); puntos y largo."""
    L = np.hypot(*(q-p)[:2]); t = np.linspace(0, 1, n)[:, None]; h = (2*t**3-3*t**2+1, t**3-2*t**2+t, -2*t**3+3*t**2, t**3-t**2)
    for _ in range(3): X = h[0]*p+h[1]*L*dp+h[2]*q+h[3]*L*dq; L = float(np.linalg.norm(np.diff(X, axis=0), axis=1).sum())
    return X, L
d3 = lambda d: np.array([*d, 0.])
class Cruce:
    """Lineas de un cruce: de cada boca de entrada a cada boca de salida que permita la calle."""
    def __init__(s, nombre, bocas, rot, Z): s.nombre, s.b, s.rot, s.Z, s.c = nombre, bocas, rot, Z, []
    def linea(s, p, dp, q, dq, tipo, k, prio=0, luz=0):
        X, L = curva(p, d3(dp), q, d3(dq)); s.c.append(dict(p=p, q=q, dp=dp, dq=dq, L=L, X=X, t=tipo, k=k, prio=prio, luz=luz, sig=[], ant=[])); return len(s.c)-1
    def hacer(s):
        der = lambda d: np.array([d[1], -d[0]]); ent, sal = {}, {}; ST = .6
        for i, b in enumerate(s.b):                                   # b["d"]: hacia fuera
            p = np.array([*b["p"], b["z"]])
            if b["un"] <= 0: o = d3(der(-b["d"]))*b["o"]; ent[i] = s.linea(p+o, -b["d"], p+o-d3(b["d"])*ST, -b["d"], "e", i)
            if b["un"] >= 0: o = d3(der(b["d"]))*b["o"]; sal[i] = s.linea(p+o-d3(b["d"])*ST, b["d"], p+o, b["d"], "s", i)
        une = lambda a, b: (s.c[a]["sig"].append(b), s.c[b]["ant"].append(a))
        if s.rot: s.anillo(ent, sal, une)
        else:
            r = [RANGO[b["hw"]] for b in s.b]; m = min(r); top = [i for i in range(len(r)) if r[i] == m]; pral = set(max(itertools.combinations(top, 2), key=lambda t: -s.b[t[0]]["d"]@s.b[t[1]]["d"])) if len(top) > 1 else set(top)
            for i, a in ent.items():
                for j, b in sal.items():
                    if i == j: continue
                    g = np.degrees(np.arctan2(*(lambda x, y: (x[0]*y[1]-x[1]*y[0], x@y))(-s.b[i]["d"], s.b[j]["d"])))
                    if abs(g) > 165: continue
                    luz = 0 if abs(g) < 30 else 4 if g > 0 else 3; prio = (12 if not luz else 11 if luz == 3 else 10) if i in pral else (5 if luz == 3 else 4)
                    une(a, k := s.linea(s.c[a]["q"], s.c[a]["dq"], s.c[b]["p"], s.c[b]["dp"], "g", j, prio, luz)); une(k, b)
        s.limpia(); s.marcas(); s.cortes()
    def anillo(s, ent, sal, une):
        c, ra = s.rot; ang = lambda i: np.arctan2(*(s.b[i]["p"]-c)[::-1]) % (2*np.pi); O = sorted(range(len(s.b)), key=ang); pt = []      # se gira en sentido contrario al reloj
        z = lambda p: float(altura(s.Z, p[None])[0])+.02
        for i in O:
            da = min(.5, 5.5/ra)
            if i in sal: pt.append((ang(i)-da, "s", i))
            if i in ent: pt.append((ang(i)+da, "e", i))
        pt = sorted((a % (2*np.pi), t, i) for a, t, i in pt); W = []
        for k, (a, t, i) in enumerate(pt): h = np.array([np.cos(a), np.sin(a)]); p = c+h*ra; W.append((np.array([*p, z(p)]), np.array([-h[1], h[0]]), a))
        n = len(pt); llega = collections.defaultdict(list); sale = collections.defaultdict(list)
        for k in range(n):
            m = (k+1) % n; da = (W[m][2]-W[k][2]) % (2*np.pi) or 2*np.pi; N = max(1, int(np.ceil(da/1.2))); A = [W[k][:2]]
            for v in range(1, N): a = W[k][2]+da*v/N; h = np.array([np.cos(a), np.sin(a)]); p = c+h*ra; A.append((np.array([*p, z(p)]), np.array([-h[1], h[0]])))
            A.append(W[m][:2]); L = [s.linea(*x, *y, "r", None, 12) for x, y in zip(A, A[1:])]; [une(x, y) for x, y in zip(L, L[1:])]; sale[k].append(L[0]); llega[m].append(L[-1])
        for k, (a, t, i) in enumerate(pt):
            if t == "e": une(ent[i], x := s.linea(s.c[ent[i]]["q"], s.c[ent[i]]["dq"], *W[k][:2], "g", None, 4)); llega[k].append(x)
            else: x = s.linea(*W[k][:2], s.c[sal[i]]["p"], s.c[sal[i]]["dp"], "g", i, 12, 3); une(x, sal[i]); sale[k].append(x)
            [une(x, y) for x in llega[k] for y in sale[k]]
    def limpia(s):
        """Fuera las lineas que no llegan a ninguna salida o a las que no llega nadie."""
        while True:
            mal = {i for i, c in enumerate(s.c) if c["t"] != "s" and not c["sig"] or c["t"] != "e" and not c["ant"]}
            if not mal: return
            v = {o: n for n, o in enumerate(i for i in range(len(s.c)) if i not in mal)}; s.c = [c for i, c in enumerate(s.c) if i not in mal]
            for c in s.c: c["sig"] = [v[x] for x in c["sig"] if x in v]; c["ant"] = [v[x] for x in c["ant"] if x in v]
    def marcas(s):
        def alcanza(i, k, t):
            v, p, m = {i}, [i], 0
            while p:
                x = p.pop(); c = s.c[x]
                if c["t"] == t: m |= 1 << c["k"]
                for y in c[k]:
                    if y not in v: v.add(y); p.append(y)
            return m
        for i, c in enumerate(s.c): c["a"], c["de"] = alcanza(i, "sig", "s"), alcanza(i, "ant", "e")
    def cortes(s):
        """Donde se tocan las lineas: arranques comunes, finales comunes y cruces."""
        s.i = []; n = len(s.c); rad = lambda L: round(min(14., max(4., L)), 2)
        for tipo, k, f in ((0x10000, "ant", 0), (0x20000, "sig", 1)):
            G = collections.defaultdict(list)
            for i, c in enumerate(s.c):
                if c[k]: G[tuple(np.round(c["p" if f == 0 else "q"][:2], 2))].append(i)
            for g in G.values():
                if len(g) > 1:
                    r = rad(min(s.c[i]["L"] for i in g))
                    for q, i in enumerate(g): s.i.append((i, s.c[i]["L"] if f else 0., r, tipo | len(g) << 4 if q == 0 else 0))
        for a, b in itertools.combinations(range(n), 2):
            x, y = s.c[a], s.c[b]
            if not x["prio"] or not y["prio"] or x["t"] != "g" and y["t"] != "g" or min(np.linalg.norm(p-q) for p in (x["p"], x["q"]) for q in (y["p"], y["q"])) < .05: continue
            D = np.hypot(*(x["X"][:, None, :2]-y["X"][None, :, :2]).transpose(2, 0, 1)); i, j = np.unravel_index(D.argmin(), D.shape)
            if D[i, j] < 1.2: s.i += [(a, x["L"]*i/16, 6., 0x20), (b, y["L"]*j/16, 6., 0)]
        # como en SCS: solo lleva prioridad lo que se junta o se cruza. Un anillo entero con prioridad es una zona de cruce sin fin y cuelga el juego
        usa, g = set(), 0
        for i, _, _, f in s.i:
            g = f or g
            if not g & 0x10000: usa.add(i)
        for i, c in enumerate(s.c):
            if i not in usa: c["prio"] = 0
        R = [c for c in s.c if c["t"] == "r"]; assert not R or any(not c["prio"] for c in R), (s.t if hasattr(s, "t") else "", "anillo sin tramo libre")
        def ciclo(i, v):
            """Vuelta de lineas con prioridad: no puede haber ninguna."""
            return any(j in v or ciclo(j, v | {j}) for j in s.c[i]["sig"] if s.c[j]["prio"])
        assert not any(ciclo(i, {i}) for i, c in enumerate(s.c) if c["prio"]), "zona de cruce sin fin"
def estribos(T, q, s, L, Z):
    """El tablero empieza donde el terreno aun no ha empezado a caer (hasta 20 m antes del punto de OSM)."""
    h = lambda t: float(altura(Z, np.array([[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]]))[0]); o = []
    for a, b, y in T:
        a0, b0 = a, b
        while a > 4 and a0-a < 20 and h(a-2)-h(a) > .12: a -= 2
        while b < L-4 and b-b0 < 20 and h(b+2)-h(b) > .12: b += 2
        o.append((a if a > 4 else 0., b if b < L-4 else L, y))
    return o
def tablero(z, f, T):
    """En los puentes, la altura va recta de estribo a estribo."""
    for a, b, y in T:
        i, j = int(np.abs(f-a).argmin()), int(np.abs(f-b).argmin())
        if y is not None: z[i if a == 0 else j] = y
        z[i:j+1] = np.interp(f[i:j+1], [f[i], f[j]], [z[i], z[j]])
    return z
def montar(Z=None, g=None, pref="alx_"):
    """Sin argumentos, la ciudad. El circuito pasa sus alturas y su grafo (scripts/circuito/red_circuito.py)."""
    Z = np.load("salida/replica/alturas.npy") if Z is None else Z; P, B, an = g or grafo(); nudo, E = tramos(P, B); print(len(nudo), "nudos,", len(E), "tramos,", len(an), "rotondas")
    grupo = {k: k for k in nudo}
    def raiz(k):
        while grupo[k] != k: k = grupo[k]
        return k
    gr = collections.Counter(); [gr.update([x["a"], x["b"]]) for x in E]
    brazos = {k: gr[k] for k in nudo}; aviso = 0
    par = collections.defaultdict(list)                              # isleta de entrada a una rotonda: el ramal que entra y el que sale son la misma calle
    for x in E:
        if x["b"] in nudo and x["a"] in nudo and "rot" in (x["a"][0], x["b"][0]) and x["a"][0] != x["b"][0] and largo(x["q"]) < ISLETA[0]: par[tuple(sorted((x["a"], x["b"]), key=lambda k: k[0] != "rot"))].append(x)
    for (a, k), L in par.items():
        if len(L) > 1 and raiz(k) == k: grupo[k] = a; brazos[a] += brazos[k]-2*len(L)
    for x in sorted(E, key=lambda x: largo(x["q"])):                 # cruces casi pegados: una sola pieza
        a, b = (raiz(x["a"]), raiz(x["b"])) if x["b"] in nudo and x["a"] in nudo else (0, 0)
        if a == b or largo(x["q"]) >= JUNTA: continue
        if a[0] == "rot" and b[0] == "rot" or brazos[a] == 1 or brazos[b] == 1 or brazos[a]+brazos[b]-2 > 6: aviso += 1; continue
        if b[0] == "rot": a, b = b, a
        grupo[b] = a; brazos[a] += brazos[b]-2
    for _ in range(4):                                              # piezas vecinas unidas por varios ramales cortos: tambien una sola
        V = collections.defaultdict(list); br = collections.Counter()
        for x in E:
            a, b = [raiz(x[k]) if x[k] in nudo else x[k] for k in "ab"]
            if a != b: V[tuple(sorted((a, b), key=str))].append(largo(x["q"])); br.update([a, b])
        for (a, b), L in V.items():
            if len(L) < 2 or max(L) > 30 or a not in nudo or b not in nudo or raiz(a) != a or raiz(b) != b or a[0] == b[0] == "rot" or br[a]+br[b]-2*len(L) > 6: continue
            if b[0] == "rot": a, b = b, a
            grupo[b] = a; br[a] += br[b]-2*len(L)
    E = [x for x in E if x["b"] not in nudo or x["a"] not in nudo or raiz(x["a"]) != raiz(x["b"]) or largo(x["q"]) > ISLETA[1]]; bocas = collections.defaultdict(list); S = []
    for x in E:
        q = x["q"]; L = largo(q); ka = raiz(x["a"]) if x["a"] in nudo else x["a"]; kb = raiz(x["b"]) if x["b"] in nudo else x["b"]; x["ka"], x["kb"] = ka, kb
        x["da"], x["db"] = [min(BOCA, L*.36) for _ in (0, 1)]
        gan = [sum(1 for y in E for k in ("a", "b") if (raiz(y[k]) if y[k] in nudo else y[k]) == t) for t in (ka, kb)]; x["gr"] = gan
        if gan[0] == 1: x["da"] = 0.
        if gan[1] == 1: x["db"] = 0.
        x["t"] = corta(q, x["da"], L-x["db"])
    ids = {k: f"{pref}{i:03d}" for i, k in enumerate(sorted({t for x in E for t, g in ((x["ka"], x["gr"][0]), (x["kb"], x["gr"][1])) if g > 1}, key=str))}
    off = lambda x: 0. if x["un"] else .45 if x["w"] < 5. else 1.35 if x["w"] < 6.6 else 1.7
    for i, x in enumerate(E):
        t = x["t"]; m = max(3, int(largo(t)/2)+1); s = np.linspace(0, largo(t), m); s0 = np.r_[0, np.cumsum(np.hypot(*np.diff(t, axis=0).T))]; t = np.column_stack([np.interp(s, s0, t[:, 0]), np.interp(s, s0, t[:, 1])])
        k = np.array(t); 
        for _ in range(4): k[1:-1] = (k[:-2]+2*k[1:-1]+k[2:])/4
        k = centra(k); x["t"] = k; x["o"] = off(x)
        for lado, kk, p, d in ((0, x["ka"], k[0], u(k[min(2, m-1)]-k[0])), (1, x["kb"], k[-1], u(k[-min(3, m)]-k[-1]))):
            if kk in ids: bocas[kk].append(dict(x=i, lado=lado, p=p, d=d, un=x["un"]*(1 if lado == 0 else -1), hw=x["hw"], o=x["o"], z=float(altura(Z, p[None])[0])+.02))
    # la primera boca de cada pieza tiene que ser de una calle que llega
    K = list(ids); c = np.full((len(K), len(E)), 1e6)
    for i, k in enumerate(K):
        for b in bocas[k]: x = E[b["x"]]; llega = b["lado"] == 1; c[i, b["x"]] = min(c[i, b["x"]], 0 if x["ka"] == x["kb"] else 1 if llega else 2 if not x["un"] else 30)
    giro = 0; prim = {}
    for i, j in zip(*linear_sum_assignment(c)):
        assert c[i, j] < 1e5, f"{ids[K[i]]} sin calle que llegue"
        lado = next(b["lado"] for b in bocas[K[i]] if b["x"] == j and (b["lado"] == 1 or E[j]["ka"] != E[j]["kb"])); prim[K[i]] = (j, lado); E[j]["gira"] = lado == 0; giro += lado == 0
    pz = []
    for k in K:
        B_ = sorted(bocas[k], key=lambda b: (b["x"], b["lado"]) != prim[k]); cr = Cruce(ids[k], B_, an[k[1]] if k[0] == "rot" else None, Z); cr.hacer(); assert len(B_) <= 6, (ids[k], len(B_))
        assert all(len(c["sig"]) <= 4 and len(c["ant"]) <= 4 for c in cr.c), (ids[k], "mas de 4 lineas seguidas")
        for n, b in enumerate(B_): E[b["x"]]["na" if b["lado"] == 0 else "nb"] = n
        g = lambda v: [round(float(a), 4) for a in v]; ce = an[k[1]][0] if k[0] == "rot" else np.mean([b["p"] for b in B_], 0)
        pz.append(dict(t=ids[k], rot=k[0] == "rot", centro=g([*ce, altura(Z, ce[None])[0]]), nodos=[dict(p=g([*b["p"], b["z"]]), d=g(-b["d"])) for b in B_], cortes=[[int(a), round(float(p), 3), r, f] for a, p, r, f in cr.i],
                       curvas=[dict(p=g(c["p"]), q=g(c["q"]), dp=g(c["dp"]), dq=g(c["dq"]), L=round(c["L"], 3), t=c["t"], k=c["k"], prio=c["prio"], luz=c["luz"], sig=c["sig"], ant=c["ant"], a=c["a"], de=c["de"]) for c in cr.c]))
    vias = []
    for x in E:
        q = x["t"]; L = largo(q); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; T = estribos(en_via(q), q, s, L, Z); c_ = sorted({0., L, *[a for t in T for a in t[:2]]}); c_ = [a for k, a in enumerate(c_) if k == 0 or a-c_[k-1] > 1 or a == L]; f = np.concatenate([np.linspace(a, b, max(1, round((b-a)/16))+1)[:-1] for a, b in zip(c_, c_[1:])]+[[L]]); p = np.column_stack([np.interp(f, s, q[:, 0]), np.interp(f, s, q[:, 1])]); h = 1.5
        g = np.column_stack([np.interp(np.minimum(f+h, L), s, q[:, a])-np.interp(np.maximum(f-h, 0), s, q[:, a]) for a in (0, 1)]); g /= np.hypot(*g.T)[:, None]
        v = dict(n=x["n"], hw=x["hw"], a=ids.get(x["ka"]), b=ids.get(x["kb"]), na=x.get("na"), nb=x.get("nb"), un=x["un"], o=x["o"], w=round(x["w"], 2), p=np.column_stack([p, tablero(altura(Z, p)+.02, f, T)]).round(4).tolist(), aire=[any(a-.1 < (u_+w_)/2 < b+.1 for a, b, _ in T) for u_, w_ in zip(f, f[1:])], d=g.round(5).tolist())
        for c_, l in ((v["a"], 0), (v["b"], -1)):                    # en la boca, el rumbo exacto de la pieza
            if c_: k = next(y for y in pz if y["t"] == c_)["nodos"][v["na" if l == 0 else "nb"]]["d"]; v["d"][l] = [-k[0], -k[1]] if l == 0 else k
        if x.get("gira"): v.update(a=v["b"], b=v["a"], na=v["nb"], nb=v["na"], un=-v["un"], p=v["p"][::-1], aire=v["aire"][::-1], d=[[-a, -b] for a, b in v["d"][::-1]])
        vias.append(v)
    ent = sum(1 for z in pz for c in z["curvas"] if c["t"] == "e"); print(len(pz), "piezas;", collections.Counter(len(z["nodos"]) for z in pz), ";", sum(z["rot"] for z in pz), "rotondas;", len(vias), "calles,", round(sum(largo(np.array(v["p"])[:, :2]) for v in vias)/1000, 1), "km; giradas", giro, "; en contra del sentido", sum(v["un"] < 0 for v in vias), "; pegados sin juntar", aviso, "; entradas", ent)
    print("cruces por pieza: curvas max", max(len(z["curvas"]) for z in pz), "cortes max", max(len(z["cortes"]) for z in pz)); return dict(piezas=pz, vias=vias)
# donde sigue cada carretera fuera de la ciudad (sitio aproximado en el juego); data/salidas_ciudad.json lo usa scripts/red
SALIDAS = {"s_zaragoza": (-51133, 47737), "s_tev7032": (-49680, 47330), "s_caspe": (-47703, 47676), "s_morella": (-47552, 48137), "s_ronda_sur": (-48678, 49582), "s_n232_este": (-48876, 49590), "s_a1409": (-49310, 49499), "s_n232_oeste": (-51176, 47926)}
def salidas(R):
    c = json.load(open("data/ciudad_1a1.json", encoding="utf-8")); g = np.radians(c["giro"]); C, S = np.cos(g), np.sin(g); gira = lambda x, y: np.array([C*x+S*y, S*x-C*y]); O = {}
    F = [(i, l, gira(*v["p"][l][:2])+[c["x"], c["z"]]) for i, v in enumerate(R["vias"]) for k, l in (("a", 0), ("b", -1)) if v[k] is None]
    for n, q in SALIDAS.items():
        i, l, p = min(F, key=lambda f: np.hypot(*(f[2]-q))); assert np.hypot(*(p-q)) < 25, (n, p.tolist(), [f[2].round().tolist() for f in F if np.hypot(*(f[2]-q)) < 400]); v = R["vias"][i]; d = gira(*v["d"][l])*(1 if l == -1 else -1)
        O[n] = dict(calle=i, punta="b" if l == -1 else "a", p=p.round(3).tolist(), fuera=d.round(6).tolist(), alt=round(v["p"][l][2], 3))
    return O
def hundir(R):
    """El terreno, medio metro por debajo de cada tablero, para que no asome hierba en el puente; en el estribo (4 m), a ras."""
    C, Z = np.load("salida/replica/nivel.npy"), np.load("salida/replica/alturas.npy"); G = np.dstack(np.meshgrid(np.arange(Z.shape[1])*4.+e.X0[0], np.arange(Z.shape[0])*4.+e.X0[1])); n = 0
    for v in R["vias"]:
        k = [j for j, a in enumerate(v["aire"]) if a]
        if not k: continue
        p = np.array(v["p"])[k[0]:k[-1]+2]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; f = np.arange(4., s[-1]-4+1e-6, 1.); q = np.c_[[np.interp(f, s, p[:, i]) for i in range(3)]].T
        m = (np.abs(G-q[:, :2].mean(0)).max(2) < s[-1]); ij = np.argwhere(m); d = np.hypot(*(G[m][:, None]-q[None, :, :2]).transpose(2, 0, 1)); a = d.argmin(1); z = q[a, 2]-.5; b = (d.min(1) < 9.5) & (a > 0) & (a < len(q)-1) & (Z[m] > z)
        for (i, j), z_ in zip(ij[b], z[b]): C[i, j] += z_-Z[i, j]; Z[i, j] = z_; n += 1
    np.save("salida/replica/nivel.npy", C); np.save("salida/replica/alturas.npy", Z); print("terreno hundido bajo los puentes:", n*16, "m2")
if __name__ == "__main__":
    R = montar(); hundir(R); json.dump(R, open("salida/replica/red_ciudad.json", "w", encoding="utf-8"), ensure_ascii=False); json.dump(salidas(R), open("data/salidas_ciudad.json", "w", encoding="utf-8"), indent=1); print("salidas de la ciudad:", len(SALIDAS))
