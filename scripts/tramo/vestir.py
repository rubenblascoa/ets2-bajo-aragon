"""Coloca los edificios del tramo de muestra: los reales de Catastro, en su orden y lado, con el modelo de Iberia que mas se parece
(fachada, plantas y uso), sin solaparse. Como el tramo va a 1:2 y los edificios a tamaño real, no caben todos: se quedan los que mas se ven.
Lee data/red.json, data/fachadas_tramo.json, salida/medidas.csv. -> data/tramo_vestido.json   Uso: python scripts/tramo/vestir.py"""
import csv, json, math, random, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8"); random.seed(11)
R = json.load(open("data/red.json", encoding="utf-8")); PZ = {p["nombre"]: p for p in R["piezas"]}
TRAMO = [("poligono_norte", "gasolinera"), ("gasolinera", "avda_zaragoza"), ("avda_zaragoza", "n232a_n211a")]
EN = [next(e for e in R["enlaces"] if (e["de"], e["a"]) == t) for t in TRAMO]
MED = {r["token"]: r for r in csv.DictReader(open("salida/medidas.csv", encoding="utf-8"), delimiter=";")}
# cara: hacia donde mira la fachada en el modelo (visto en scripts/catalogo.sh). tipo: que edificios reales puede representar. plantas aproximadas
C = [("ibe_4", "-z", "casa", 2, ["default", "v1"]), ("ibe_5", "-z", "casa", 2, ["default", "v1"]), ("ibe_1", "-z", "casa", 2, ["default", "v1"]), ("ibe_8", "-z", "casa", 2, ["default", "v1"]),
     ("ibe_0", "-z", "casa", 2, ["default", "v1"]), ("ibe_3", "-z", "casa", 2, ["default", "v1"]), ("ibe_2", "-z", "casa", 2, ["default"]),
     ("ibe_9", "+z", "casa", 2, ["base"]), ("ibe_1m006", "-z", "casa", 1, ["var1", "var2"]),
     ("ibe_22", "+z", "piso", 3, ["orig_close"]), ("ibe_17", "+z", "piso", 4, ["base"]), ("ibe_12", "+z", "piso", 4, ["default"]), ("ibe_20001", "+z", "piso", 4, ["tiles", "brick"]), ("ibe_2r001", "+z", "piso", 3, ["plaster", "brick"]),
     ("ibe_2g003", "+z", "piso", 4, ["win_ends"]), ("ibe_0900k", "+z", "piso", 3, ["default"]), ("ibe_27", "+z", "oficina", 3, ["v1"]), ("ibe_1l001", "-z", "piso", 5, ["default"]),
     ("ibe_16", "+z", "nave", 1, ["base"]), ("ibe_24", "+z", "nave", 1, ["base"]), ("ibe_23", "+z", "nave", 1, ["garage"]), ("ibe_7", "+z", "nave", 1, ["back_full"]), ("ibe_13", "+z", "nave", 2, ["full_house"]), ("ibe_6", "+z", "nave", 2, ["base"]),
     ("ibe_0z001", "-z", "nave", 2, ["shop", "garage"]), ("ibe_0u001", "-z", "tienda", 2, ["default"]), ("ibe_0w007", "-z", "tienda", 2, ["v0", "v1", "v2"]), ("ibe_0v003", "+z", "tienda", 1, ["var1", "var2", "var3"]), ("ibe_1r002", "+z", "tienda", 2, ["es_1", "es_2"]),
     ("ibe_18", "+z", "bar", 1, ["full_house"]), ("ibe_11001", "-z", "hotel", 3, ["default"]), ("ibe_0900i", "-z", "tienda", 2, ["front"]), ("ibe_1l005", "-z", "oficina", 1, ["default"])]
SIRVE = {"residential": {"casa", "piso"}, "industrial": {"nave", "tienda"}, "2_retail": {"tienda", "nave", "bar"}, "1_office": {"oficina", "nave"}, "3_publicServices": {"oficina", "piso"}, "?": {"casa"}}

def caja(t, cara):
    m = MED[t]; x0, z0, w, d = float(m["min_x"]), float(m["min_z"]), float(m["ancho_x"]), float(m["fondo_z"])
    # fachada, fondo, centro a lo largo y distancia del origen a la linea de fachada
    return (w, d, x0+w/2, -z0) if cara == "-z" else (w, d, -(x0+w/2), z0+d)

ejes, base = [], 0.
for e in EN:
    x = np.array(e["eje"]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(x, axis=0).T))]; ejes.append((base, base+s[-1], x, s)); base += s[-1]
print("tramo por enlaces", [round(b-a) for a, b, *_ in ejes])
F = json.load(open("data/fachadas_tramo.json", encoding="utf-8")); LT = max(b["s"] for b in F)
eje_total = np.vstack([x for *_, x, _ in ejes]); tot = [np.array(e["eje"]) for e in R["enlaces"]]
centros = [(np.array(PZ[n]["centro"]), r) for n, r in (("poligono_norte", 40), ("avda_zaragoza", 40), ("n232a_n211a", 34))]
g = PZ["gasolinera"]; G = np.array([[math.cos(g["giro"]), -math.sin(g["giro"])], [math.sin(g["giro"]), math.cos(g["giro"])]]); parcela = (np.array(g["centro"]), G, (-68, 62, -20, 42))
puesto = []                                                        # rectangulos ocupados: centro, direccion, medio ancho, medio fondo
def esquinas(c, d, a, b): n = np.array([-d[1], d[0]]); return np.array([c+d*a+n*b, c+d*a-n*b, c-d*a-n*b, c-d*a+n*b])
def choca(P, Q):
    for A in (P, Q):
        for i in range(2):
            v = A[i+1]-A[i]; v = v/np.hypot(*v); p, q = P@v, Q@v
            if p.max() <= q.min()+.02 or q.max() <= p.min()+.02: return False
    return True
def libre(P, margen):
    q = np.vstack([P[i]+(P[(i+1) % 4]-P[i])*t for i in range(4) for t in np.linspace(0, 1, 9)[:-1]]+[P.mean(0)])
    for x in tot:
        if np.hypot(*(q[:, None]-x[None]).transpose(2, 0, 1)).min() < margen: return False
    for c, r in centros:
        if np.hypot(*(q-c).T).min() < r: return False
    l = (q-parcela[0])@parcela[1]; m = parcela[2]
    if ((l[:, 0] > m[0]-2) & (l[:, 0] < m[1]+2) & (l[:, 1] > m[2]-2) & (l[:, 1] < m[3]+2)).any(): return False
    return not any(choca(P, o) for o in puesto)

tipo_de = {c[0]: c[2] for c in C}; ant = {}
sal, usado = [], []                                                # usado: (modelo, variante, posicion) para no repetir fachada a menos de 100 m
for lado in ("der", "izq"):
    for b in [b for b in F if b["lado"] == lado and b["retranqueo"] < 32]:
        s0 = b["s"]/LT*base; tipos = SIRVE.get(b["uso"], {"nave"})
        if b["ref"].startswith("9987504"): tipos = {"oficina", "piso"}
        cand = []
        for t, cara, tipo, pl, vs in C:
            w, f, cx, fr = caja(t, cara)
            if tipo not in tipos: continue
            for v in vs: cand.append((abs(math.log(w/max(b["fachada"], 5)))*1.4+abs(pl-min(b["plantas"], 5))*.5+random.random()*.15, t, v, cara, w, f, cx, fr))
        hecho = False
        for _, t, v, cara, w, f, cx, fr in sorted(cand):
            pega = [ant[lado][0]+w/2+.05] if cara == "-z" and tipo_de[t] == "casa" and lado in ant and abs(ant[lado][0]+w/2-s0) < 22 else []       # casa entre medianeras: pegada a la anterior
            for s in pega+[s0+d for d in (0, 4, -4, 8, -8, 12, -12, 18)]:
                k = next((k for k in ejes if k[0] <= s <= k[1]), None)
                if k is None: continue
                q = s-k[0]; o = np.array([np.interp(q, k[3], k[2][:, 0]), np.interp(q, k[3], k[2][:, 1])]); u = np.array([np.interp(min(q+3, k[3][-1]), k[3], k[2][:, i])-np.interp(max(q-3, 0), k[3], k[2][:, i]) for i in (0, 1)]); u /= np.hypot(*u)
                if any(tt == t and vv == v and np.hypot(*(o-oo)) < 100 for tt, vv, oo in usado): continue
                n = np.array([-u[1], u[0]])*(1 if lado == "der" else -1); r = ant[lado][1] if pega and s == pega[0] else max(10.2, min(b["retranqueo"], 24))
                P = esquinas(o+n*(r+f/2), u, w/2, f/2)
                if not libre(P, 9.6): continue
                h = -n; yaw = math.atan2(-h[0], -h[1]) if cara == "-z" else math.atan2(h[0], h[1])
                dcha = np.array([-h[1], h[0]])                     # derecha de quien mira en el sentido de la fachada
                pos = o+n*(r+fr)-dcha*cx*1.0
                puesto.append(P); ant[lado] = (s+w/2, r); usado.append((t, v, o)); hecho = True
                sal.append(dict(modelo=t, variante=v, aspecto=MED[t]["aspectos"].split(",")[0], x=round(float(pos[0]), 2), z=round(float(pos[1]), 2), giro=round(yaw, 4), planta=P.round(2).tolist(), real=b["ref"], uso=b["uso"], s=round(float(s)), lado=lado, ini=float(s-w/2), fin=float(s+w/2), r=float(r)))
                break
            if hecho: break
for b in sal: b["vista"] = 900 if float(MED[b["modelo"]]["alto_y"]) > 14 else 600
# castillo en su cerro, orientado como el real (eje largo de Catastro); modelo provisional de Iberia hasta la etapa del monumento
CAS = np.array([-48832., 48445.]); a = math.radians(0); d = np.array([math.cos(a), math.sin(a)])
sal.append(dict(modelo="ibe_2000t", variante="default", aspecto="default", x=CAS[0], z=CAS[1], giro=0., planta=esquinas(CAS, d, 28, 42).round(2).tolist(), real="castillo", uso="monumento", s=-1, vista=1500))
# farolas: cada 28 m, alternando lado, en el borde de la acera; postes y mobiliario van con la carretera
far = []
for i, (a, b, x, s) in enumerate(ejes):
    for j, q in enumerate(np.arange(8, s[-1]-4, 14.)):
        o = np.array([np.interp(q, s, x[:, 0]), np.interp(q, s, x[:, 1])]); u = np.array([np.interp(min(q+3, s[-1]), s, x[:, i])-np.interp(max(q-3, 0), s, x[:, i]) for i in (0, 1)]); u /= np.hypot(*u)
        n = np.array([-u[1], u[0]])*(1 if j % 2 else -1); p = o+n*7.6
        l = (p-parcela[0])@parcela[1]; m = parcela[2]
        if m[0] < l[0] < m[1] and m[2] < l[1] < m[3]: continue
        far.append(dict(x=round(float(p[0]), 2), z=round(float(p[1]), 2), hacia=(-n).round(4).tolist()))
# --- mobiliario: objetos sueltos (def sign), pinturas y parches (def curve) y muros entre parcelas ---
def punto(k, q, lat):
    """Punto a q metros del inicio del enlace k y lat a la derecha del eje; y sentido de avance."""
    a, b, x, s = ejes[k]; g = lambda t: np.array([np.interp(np.clip(t, 0, s[-1]), s, x[:, 0]), np.interp(np.clip(t, 0, s[-1]), s, x[:, 1])]); u = g(q+2)-g(q-2); u /= np.hypot(*u); return g(q)+np.array([-u[1], u[0]])*lat, u
obj, cur = [], []
def pon(modelo, k, q, lat, mira=None, clase="senal", variante="", aspecto=""):
    p, u = punto(k, q, lat); h = u if mira is None else mira*np.array([-u[1], u[0]])      # mira: +1 hacia la derecha del avance, -1 hacia la izquierda
    obj.append(dict(modelo=modelo, clase=clase, variante=variante, aspecto=aspecto, x=round(float(p[0]), 2), z=round(float(p[1]), 2), rumbo=h.round(4).tolist()))
ASP = {"ibe_14016": ["1_ibe", "2_ibe", "3_ibe"], "ibe_1200b": ["original"], "ibe_12006": ["original", "grey"]}
def linea(modelo, var, puntos, alto=.02): cur.append(dict(aspecto=random.choice(ASP.get(modelo, ["default"])), modelo=modelo, variante=var, puntos=[[round(float(v), 2) for v in p] for p in puntos], alto=alto))
def cruza(k, q): pon("dlc_no_457", k, q, 0, None, "modelo", "vis", "default"); obj[-1]["alto"] = .015
INV = [r for r in csv.DictReader(open("data/inventario.csv", encoding="utf-8")) if r["carretera"] == "N-232a"]
reales = {t: sum(r["tipo"] == t for r in INV) for t in ("parada de bus", "paso de peatones")}
for k, q in ((1, 14), (1, 104), (1, 214), (2, 14), (2, 70), (2, 127)): cruza(k, q)
for k, q, l in ((1, 60, 1), (1, 178, -1), (2, 52, 1)):             # marquesinas abiertas a la calzada
    pon("ibe_11008", k, q, 8.6*l, -l, "modelo", "es1" if l > 0 else "es2", "adv02" if k == 1 else "adv04"); pon("dlc_no_243", k, q+4, 8.6*l, -l)
for k, q, l in ((1, 36, -1), (1, 140, 1), (2, 28, -1), (2, 96, 1)):
    for j, m in enumerate(("dlc_fr_22", "dlc_fr_25", "dlc_fr_23")): pon(m, k, q+j*1.9, 8.75*l, -l)
for k, q, l in ((1, 88, 1), (1, 92, 1), (1, 196, -1), (2, 60, -1), (2, 63.5, -1)): pon("dlc_no_197", k, q, 9.1*l, -l)
for k, q, l in ((1, 120, -1), (2, 108, -1), (0, 30, 1)): pon("dlc_no_96", k, q, 9.3*l, -l)
for k in (1, 2):                                                   # parches y desgaste: a trozos, nunca seguidos ni iguales
    q = 10.
    while q < ejes[k][3][-1]-30:
        w = random.uniform(9, 26); lat = random.choice([-3.4, -1.6, 1.7, 3.3]); v = random.choice(["default", "decal_2m", "decal_4m"])
        linea("ibe_14016", v, [punto(k, q+w*t, lat)[0] for t in (0, .5, 1)], .015); q += w+random.uniform(8, 34)
HUECO = [("ibe_1200e", "v0"), ("ibe_1200b", "v0"), ("ibe_12006", "default"), ("ibe_0z008", "low")]; nm = 0
for lado, sg in (("der", 1), ("izq", -1)):                         # muros en los huecos: siguen la linea de fachada y dejan 6 m de paso en los largos
    B = sorted([b for b in sal if b["s"] >= 0 and b.get("lado") == lado], key=lambda b: b["ini"])
    for a, b in zip(B, B[1:]):
        g0, g1 = a["fin"]+.3, b["ini"]-.3
        if g1-g0 < 3: continue
        if g1-g0 > 22: g1 = g1-6
        k = next((i for i, e in enumerate(ejes) if e[0] <= g0 and g1 <= e[1]), None); r = max(a["r"], b["r"]) if g1-g0 < 14 else min(a["r"], b["r"]); r = min(max(r, 10.6), 18)
        if k is None: continue
        P = [punto(k, t-ejes[k][0], sg*r)[0] for t in np.linspace(g0, g1, max(2, int((g1-g0)/9)+1))]
        if not all(np.hypot(*(np.array(p)-c).T).min() > rr-4 for p in P for c, rr in centros): continue
        l = (np.array(P)-parcela[0])@parcela[1]; m = parcela[2]
        if ((l[:, 0] > m[0]) & (l[:, 0] < m[1]) & (l[:, 1] > m[2]) & (l[:, 1] < m[3])).any(): continue
        t, v = HUECO[nm % 4]; nm += 1; linea(t, v, P, -.05)
print(f"objetos {len(obj)}, lineas y parches {len(cur)-nm}, muros {nm}; en la realidad hay en la N-232a: {reales}")
json.dump(dict(edificios=sal, farolas=far, objetos=obj, curvas=cur, acera=[list(t) for t in TRAMO[1:]]), open("data/tramo_vestido.json", "w", encoding="utf-8"), indent=0)
print(f"{len(sal)} edificios de {sum(b['retranqueo'] < 32 for b in F)} reales; {len({(b['modelo'], b['variante']) for b in sal})} fachadas distintas; farolas {len(far)}")
for b in sal: print(b["s"], b["real"], b["uso"], "->", MED[b["modelo"]]["ruta"].split("/")[-1], b["variante"])
