"""Señales de Alcañiz que no vienen como punto en OpenStreetMap (pedidas por Rubén el 2027-01-01): limites, calle sin salida, aparcamiento y flechas de direccion.
Real: los limites (maxspeed de OSM), las calles sin salida (la red) y los aparcamientos (OSM). Supuesto: el sitio exacto y las flechas, que dicen la salida mas corta hacia cada destino.
mobiliario.py las coloca. Ademas escribe salida/replica/limites.json (limite de cada calle, para el navegador) y mod/def/sign (textos de las flechas, con marcos y letra del juego)."""
import collections, heapq, json, struct, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path[:0] = ["scripts/replica"]; import escena as e
LIM = {20: None, 30: "ibe_49", 40: "ibe_51", 50: "ibe_105"}        # el juego no trae la de 20 española
FLECHA = {(-1, 1): "ibe_14013", (1, 1): "ibe_14015", (1, 2): "ibe_14016", (-1, 2): "ibe_14018"}; PIE = 1.9      # el origen de estos modelos esta 1,9 m por encima del suelo (ba11 medidas)
AN = 3.05; AL = {1: .7, 2: 1.42}                                    # tablero que usa SCS en ellos
LEJOS = {"Zaragoza": "s_zaragoza", "Teruel": "s_n232_oeste", "Castellón": "s_n232_este", "Caspe": "s_caspe"}
CERCA = {"Centro ciudad": (25, 58), "Hospital": e.ll(41.04514, -.12991), "Est. autobuses": (429, -892), "Plaza de toros": e.TO, "Recinto ferial": (-1401, 221)}
def limites(R):
    """Limite de cada calle de la red: el maxspeed de OSM que mas se repite en su parte central; sin dato, 50. None en las travesias de la N-232 y la N-211."""
    T = {w["id"]: w["tags"].get("maxspeed") for w in e.J("data/osm/alcaniz_vias.json")}; V = [v for v in e.VIAS if v["hw"] not in ("pedestrian", "track", "service") and len(v["q"]) > 1]
    K = cKDTree(np.vstack([v["q"] for v in V])); I = np.concatenate([np.full(len(v["q"]), i) for i, v in enumerate(V)]); o = []
    for x in R["vias"]:
        p = np.array(x["p"])[:, :2]; c = len(p)//5; m = collections.Counter(T[V[i]["id"]] for i in I[K.query(p[c:len(p)-c or None])[1]]).most_common(1)[0][0]
        o.append(None if x["hw"].startswith("trunk") else int(m) if m and m.isdigit() and int(m) in LIM else 50)
    return o
def rumbos(R):
    """Por cada punta de calle: (pieza, calle, sentido que se aleja de la pieza)."""
    B = collections.defaultdict(list)
    for i, v in enumerate(R["vias"]):
        p = np.array(v["p"])[:, :2]
        for t, a, b, s in ((v["a"], p[0], p[min(6, len(p)-1)], 1), (v["b"], p[-1], p[max(-7, -len(p))], -1)):
            if t: B[t].append((i, (b-a)/max(np.hypot(*(b-a)), 1e-6), s))
    return B
def caminos(R):
    """Hacia cada destino, lo que falta desde cada pieza y por que calle se sale: {destino: {pieza: (segundos, calle)}}."""
    E = collections.defaultdict(list); S = json.load(open("data/salidas_ciudad.json", encoding="utf-8")); Z = {z["t"]: np.array(z["centro"][:2]) for z in R["piezas"]}; L = limites(R); o = {}
    seg = lambda i: float(np.hypot(*np.diff(np.array(R["vias"][i]["p"])[:, :2], axis=0).T).sum())/((L[i] or 80)/3.6)*(1. if R["vias"][i]["hw"].split("_")[0] in ("trunk", "secondary", "tertiary") else 1.8)+4
    for i, v in enumerate(R["vias"]):
        if v["a"] and v["b"]:
            if v["un"] >= 0: E[v["b"]].append((v["a"], i))
            if v["un"] <= 0: E[v["a"]].append((v["b"], i))
    for n, d in [*LEJOS.items(), *CERCA.items()]:
        if n in LEJOS: i = S[d]["calle"]; t0 = R["vias"][i]["a"] or R["vias"][i]["b"]; D = {t0: (seg(i), i)}
        else: t0 = min(Z, key=lambda k: np.hypot(*(Z[k]-d))); D = {t0: (0., None)}
        H = [(D[t0][0], t0)]
        while H:
            c, t = heapq.heappop(H)
            if c > D[t][0]: continue
            for u, i in E[t]:
                if c+seg(i) < D.get(u, (1e9,))[0]: D[u] = (c+seg(i), i); heapq.heappush(H, (c+seg(i), u))
        o[n] = D
    return o
def flechas(R):
    """[(calle, llega por el final?, lado, textos)]: en cada cruce de calles principales, hacia donde girar. Hacia delante no se pone nada; en las rotondas, tampoco (ver docs/errores-prueba.md)."""
    B = rumbos(R); D = caminos(R); rot = {z["t"] for z in R["piezas"] if any(np.hypot(*(np.array(z["centro"][:2])-c)) < r+6 for c, r in e.anillos())}; o = []
    for t, A in B.items():
        if len(A) < 3 or t in rot: continue
        for i, u, s in A:
            v = R["vias"][i]
            if v["hw"] not in ("secondary", "tertiary") or v["un"]*s > 0: continue      # de sentido unico que se aleja: por ahi no llega nadie
            lados = {1: [], -1: []}
            for n in D:
                if t not in D[n]: continue
                seg_, j = D[n][t]
                if j is None or j == i or seg_ < 8 or (n in CERCA and seg_ > 150): continue
                w = next((w for k, w, _ in A if k == j), None)
                if w is None: continue
                g = np.degrees(np.arctan2(-u[1]*w[0]+u[0]*w[1], -u@w))      # sobre el sentido de la marcha (-u): positivo, a la izquierda
                if 40 < abs(g) < 150: lados[-1 if g > 0 else 1].append(n)
            for l, N in lados.items():
                if N: o.append((i, s < 0, l, tuple(N[:2])))
    return o
def plantillas(F):
    """Escribe un tablero y una plantilla por cada texto distinto. -> {(lado, textos): nombre}"""
    f = lambda v: "&"+struct.pack(">f", v).hex(); esc = lambda t: '"'+"".join(chr(b) if b < 128 else f"\\x{b:02x}" for b in t.encode())+'"'; N = {}
    for l, T in sorted({(l, T) for *_, l, T in F}):
        k = len(N); n = f"ba11_f{k:02d}"; N[l, T] = n; h = AL[len(T)]; I = []; x0, x1 = (.14, AN-.48) if l > 0 else (.48, AN-.14)
        for q, d in enumerate(T):
            y = h-.06-q*.69; I.append((f"_nameless.f.ba11.{k:02x}{q+1:02x}", f' text: {esc(d)}\n font_face: "/font/sign/es_sr.font"\n font_size: {f(min(.42, (x1-x0)/(.56*len(d))))}\n text_halign: center\n text_valign: center\n font_color: 0\n font_opacity: 1\n line_spacing: {f(.2)}\n letter_spacing: 0\n id: {2000+q}\n area_name: ""\n area_idx: nil\n coords_l: {f(x0)}\n coords_r: {f(x1)}\n coords_t: {f(y)}\n coords_b: {f(y-.58)}\n z_order: {q+1}\n tag: ""\n'))
        b = f'SiiNunit\n{{\nsign_board_template : _nameless.f.ba11.{k:02x}00 {{\n board_name: "{n}"\n width: {f(AN)}\n height: {f(h)}\n model_name: ""\n items: {len(I)}\n'+"".join(f" items[{q}]: {m}\n" for q, (m, _) in enumerate(I))+" dynamic_attributes: 0\n}\n\n"+"".join(f"sign_template_text : {m} {{\n{x}}}\n\n" for m, x in I)+"}\n"
        open(f"mod/def/sign/board/{n}.sii", "w", newline="\n").write(b)
        open(f"mod/def/sign/template/{n}.sii", "w", newline="\n").write(f'SiiNunit\n{{\nsign_template : _nameless.e.ba11.{k:02x}01 {{\n template_name: "{n}"\n model_name: {FLECHA[l, len(T)]}\n stand_model_name: ""\n traffic_rule: null\n boards: 1\n boards[0]: _nameless.e.ba11.{k:02x}02\n items: 0\n dynamic_attributes: 0\n}}\n\nsign_template_board_binding : _nameless.e.ba11.{k:02x}02 {{\n area_name: _ml1\n linked_board: sign_board.{n}\n}}\n\n}}\n')
    for t, u, c in (("board", "sign_board", "sign_board"), ("template", "sign_template", "sign_templ")):
        open(f"mod/def/sign/{t}s.ba11f.sii", "w", newline="\n").write("SiiNunit\n{\n"+"".join(f'{u}_def : {c}.{n} {{\n path: "/def/sign/{t}/{n}.sii"\n}}\n\n' for n in N.values())+"}\n")
    return N
def poner(R, pon, hueco, ocupa):
    """pon y hueco(p, r) son los de mobiliario.py. Devuelve cuantas de cada clase, y cuantas no caben."""
    L = limites(R); json.dump(L, open("salida/replica/limites.json", "w")); B = rumbos(R); n = collections.Counter(); S = {s["calle"] for s in json.load(open("data/salidas_ciudad.json", encoding="utf-8")).values()}
    puestas = []
    def junto(i, a, al_reves, tok, lats, r, **k):
        """A la derecha de quien circula, a metros del principio de la calle (en su sentido)."""
        v = R["vias"][i]; q = np.array(v["p"])[:, :2]; q = q[::-1] if al_reves else q; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; a = a if a >= 0 else s[-1]+a
        for a_ in (a, a+4, a-4, a+9):
            if not 1 < a_ < s[-1]-1: continue
            p, u = (np.array([np.interp(x, s, q[:, 0]), np.interp(x, s, q[:, 1])]) for x in (a_, a_+.5)); u = (u-p)/np.hypot(*(u-p)); der = np.array([u[1], -u[0]])
            for l in lats:
                x = p+der*(v["w"]/2+l)
                if "plantilla" in k and any(np.hypot(*(x-y)) < 9 and u@w > .7 for y, w in puestas): continue      # taparia a otra flecha
                if hueco(x, r):
                    if "plantilla" in k: puestas.append((x, u))
                    pon("señal", "S", tok, x, u, r=4, **k); ocupa.append((*x, r+.1)); return True
        return False
    def muere(i, al_reves):
        """La calle acaba de verdad: no es el borde del mapa ni sigue por otra via de OSM (camino, acceso o calle peatonal)."""
        x = np.array(R["vias"][i]["p"])[0 if al_reves else -1][:2]; return e.rad(x) < 1240 and sum(np.hypot(*(w["q"]-x).T).min() < 4 for w in e.VIAS if len(w["q"]) > 1) < 2
    U = (.55, 1., 1.8, 2.7, 3.6)
    for i, v in enumerate(R["vias"]):
        for t, al_reves in ((v["a"], False), (v["b"], True)):
            if t is None or v["un"]*(-1 if al_reves else 1) < 0: continue
            otros = {L[k] for k, _, _ in B[t] if k != i}; gordas = {L[k] for k, _, _ in B[t] if k != i and R["vias"][k]["hw"] in ("secondary", "tertiary")}
            if L[i] and LIM[L[i]] and (otros-{L[i]} if L[i] < 50 else v["hw"] in ("secondary", "tertiary") and gordas & {30, 40}): n["limite "+str(L[i]) if junto(i, 9, al_reves, LIM[L[i]], U, .35) else "no cabe"] += 1
            if (v["b"] if t == v["a"] else v["a"]) is None and i not in S and len(v["p"]) > 5 and muere(i, al_reves): n["sin salida" if junto(i, 5, al_reves, "ibe_0", U, .35) else "no cabe"] += 1
    K = [(i, k) for i, v in enumerate(R["vias"]) if not v["hw"].startswith("trunk") for k in range(1, len(v["p"])-1)]; C = cKDTree([R["vias"][i]["p"][k][:2] for i, k in K])
    for z in e._g2(json.load(open("data/grande/osm/inv_zonas.json", encoding="utf-8"))):
        t = z.get("tags", {})
        if t.get("amenity") != "parking" or t.get("access") in ("private", "no", "customers") or not z.get("geometry"): continue
        p = np.mean([e.ll(g["lat"], g["lon"]) for g in z["geometry"]], 0); d, j = C.query(p)
        if e.rad(p) > 1270 or d > 45: continue
        i, k = K[j]; v = R["vias"][i]; q = np.array(v["p"])[:, :2]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; g = q[min(k+1, len(q)-1)]-q[k-1]; rev = v["un"] < 0 or (v["un"] == 0 and (p-q[k])@np.array([g[1], -g[0]]) < 0)
        n["aparcamiento" if junto(i, float(s[-1]-s[k] if rev else s[k]), rev, "ibe_67", U, .35) else "no cabe"] += 1
    F = flechas(R); N = plantillas(F)
    ya = collections.Counter()                                       # dos flechas en la misma llegada: la segunda, 14 m antes, para que no se tapen
    for i, fin, l, T in F:
        k = ya[i, fin]; ya[i, fin] += 1
        n["flecha" if junto(i, -7-14*k, not fin, FLECHA[l, len(T)], (2.2, 2.8, 3.6, 4.4), 1.75, plantilla=N[l, T], alza=PIE) else "flecha que no cabe"] += 1
    print("señales:", dict(n), ";", len(N), "textos de flecha:", sorted(" + ".join(T) for _, T in N)); return n
