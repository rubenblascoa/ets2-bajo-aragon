"""Inventario de elementos reales de la N-232 y la N-211 en Alcañiz -> data/inventario.csv
Uso: python scripts/inventario/inventario.py
Parte de OSM, IGN, DGT y Catastro. Encima se aplica data/inventario_campo.csv (vídeo, fotos y visitas), que manda siempre.
Nada sale como verificado si solo lo dice una fuente: ver docs/etapa-2b.md."""
import csv, heapq, json, math, os, re, sys, zipfile
from collections import defaultdict
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, "scripts/datos")
from geo import utm
sys.stdout.reconfigure(encoding="utf-8")
CAMPOS = "id tipo codigo texto carretera pk sentido lado lat lon estado fuente fecha prioridad verificado nota".split()
VIAS = ["N-232", "N-211", "N-232a", "N-211a"]
PASO = {"N-211": ((41.0389669, -0.1172615), (41.0408601, -0.1161633), "N-232")}   # la N-211 va por su variante, con la N-232 hasta el cruce, y no por el pueblo
A_UTM = lambda g: np.array([utm(q["lat"], q["lon"]) for q in g if q])
def lee(k): return json.load(open(f"data/{'grande/' if k in ('inv_zonas', 'inv_lineas') else ''}osm/{k}.json", encoding="utf-8"))["elements"]
def dentro(poli, p):
    n = 0; x, y = p
    for a in poli:   # cuántos lados cruza una línea hacia el este
        X1, Y1, X2, Y2 = *a[:-1].T, *a[1:].T; m = (Y1 > y) != (Y2 > y); n += int((x < (X2[m]-X1[m])*(y-Y1[m])/(Y2[m]-Y1[m])+X1[m]).sum())
    return n % 2 == 1
VIARIO = [w for w in lee("inv_vias") if "geometry" in w]; REFS = {w["id"]: w["tags"].get("ref", "").split(";") for w in VIARIO}
TERMINO = [A_UTM(m["geometry"]) for m in next(e for e in lee("termino") if e["tags"]["name"] == "Alcañiz")["members"] if m.get("role") in ("outer", "inner") and "geometry" in m]

class Eje:
    """Recorrido de una carretera con su punto kilométrico, calibrado con los hitos del IGN."""
    def __init__(s, ref):
        s.ref = ref; G = defaultdict(list); P = {}; propios = set()
        for w in VIARIO:
            m = ref in REFS[w["id"]] or ref in PASO and PASO[ref][2] in REFS[w["id"]]; k = [(round(q["lat"], 6), round(q["lon"], 6)) for q in w["geometry"]]
            for q in k: P.setdefault(q, np.array(utm(*q)))
            if ref in REFS[w["id"]]: propios |= set(k)
            for a, b in zip(k, k[1:]):
                d = float(np.hypot(*(P[a]-P[b]))); c = d*(1 if m else 6); G[a].append((b, c)); G[b].append((a, c))
        def dij(o):
            D, V, Q = {o: 0}, {}, [(0, o)]
            while Q:
                d, u = heapq.heappop(Q)
                if d > D[u]: continue
                for v, c in G[u]:
                    if d+c < D.get(v, 1e18): D[v] = d+c; V[v] = u; heapq.heappush(Q, (d+c, v))
            return D, V
        ex = lambda o: max(propios & o[0].keys(), key=lambda n: o[0][n])
        a = ex(dij(next(iter(propios)))); D, V = dij(a); c = [ex((D, V))]
        while c[-1] != a: c.append(V[c[-1]])
        if ref in PASO:
            def tramo(o, d):
                V = dij(o)[1]; r = [d]
                while r[-1] != o: r.append(V[r[-1]])
                return r[::-1]
            n = [min(P, key=lambda q: math.dist(P[q], utm(*x))) for x in PASO[ref][:2]]
            c = min((tramo(c[0], x)+tramo(x, y)[1:]+tramo(y, c[-1])[1:] for x, y in (n, n[::-1])), key=lambda r: sum(math.dist(P[a], P[b]) for a, b in zip(r, r[1:])))
        s.p = np.array([P[n] for n in c]); s.nodos = c
        s.s = np.r_[0, np.cumsum(np.hypot(*np.diff(s.p, axis=0).T))]
        t = cKDTree(np.array([P[n] for n in propios])); H = defaultdict(list)
        for h in json.load(open("data/ign/hitos_km.json", encoding="utf-8")):
            if h[1] == ID_IGN[ref]:
                e = utm(h[4], h[3]); x, d, _ = s.proy(e)
                if abs(d) < 60 and t.query(e)[0] < 60: H[h[2]].append((abs(d), x, h))
        s.hitos = {k: min(v, key=lambda i: i[0]) for k, v in H.items()}
        K = sorted((v[1], k) for k, v in s.hitos.items())
        if len(K) > 1 and K[0][1] > K[-1][1] or len(K) < 2 and s.p[0][0] > s.p[-1][0]:   # que el km crezca a lo largo del eje
            s.p = s.p[::-1]; s.s = s.s[-1]-s.s[::-1]; K = sorted((s.s[-1]-x, k) for x, k in K)
        s.K = [K[0]]; [s.K.append(q) for q in K[1:] if q[1] > s.K[-1][1] and q[0] > s.K[-1][0]]
        s.malos = len(K)-len(s.K)
    def proy(s, e):
        """Distancia a lo largo del eje, separación (positiva a la derecha en km crecientes) y punto."""
        a, b = s.p[:-1], s.p[1:]; v = b-a; L = (v**2).sum(1); L[L == 0] = 1; t = np.clip(((e-a)*v).sum(1)/L, 0, 1); q = a+v*t[:, None]
        d = np.hypot(*(q-e).T); i = d.argmin(); lado = v[i][1]*(e[0]-a[i][0])-v[i][0]*(e[1]-a[i][1])
        return float(s.s[i]+t[i]*math.sqrt(L[i])), float(d[i]*(1 if lado >= 0 else -1)), i
    def pk(s, x):
        X, Y = zip(*s.K)
        if x <= X[0]: return Y[0]-(X[0]-x)/1000
        if x >= X[-1]: return Y[-1]+(x-X[-1])/1000
        return float(np.interp(x, X, Y))
ID_IGN = {"N-232": "LI600000000175", "N-211": "LI600000000335", "N-232a": "LI600000000342", "N-211a": "LI600000000536"}
EJE = {r: Eje(r) for r in VIAS}
PROPIO = {r: cKDTree(np.vstack([A_UTM(w["geometry"]) if len(w["geometry"]) < 2 else np.vstack([np.linspace(a, b, max(2, int(np.hypot(*(b-a))/15)+1)) for a, b in zip(A_UTM(w["geometry"]), A_UTM(w["geometry"])[1:])]) for w in VIARIO if r in REFS[w["id"]]])) for r in VIAS}
TODAS = cKDTree(np.vstack([PROPIO[r].data for r in VIAS]))
def cerca(g):
    """Índice del vértice más próximo a cualquiera de las carreteras, y a cuántos metros."""
    d = TODAS.query(np.array([utm(*p) for p in g]))[0]; i = int(d.argmin()); return i, d[i]
def situa(e, tope):
    """Carretera más cercana, pk, lado y distancia; None si queda más lejos de 'tope' metros o fuera del término."""
    r, d = min(((r, PROPIO[r].query(e)[0]) for r in VIAS), key=lambda x: x[1])
    if d > tope or not dentro(TERMINO, e): return None
    x, l, _ = EJE[r].proy(e); return r, round(EJE[r].pk(x), 3), "derecha" if l >= 0 else "izquierda", float(d)
F = {}
def pon(id, tipo, e, tope, fuente, pri, codigo="", texto="", sentido="", lado=None, fecha="", ver="no", nota="", ll=None, estado="desconocido"):
    q = situa(np.array(e), tope)
    if not q: return
    F[id] = dict(id=id, tipo=tipo, codigo=codigo, texto=texto, carretera=q[0], pk=f"{q[1]:.3f}", sentido=sentido, lado=(q[2] if q[3] > 3 else "calzada") if lado is None else lado, lat=round(ll[0], 6), lon=round(ll[1], 6), estado=estado, fuente=fuente, fecha=fecha[:10], prioridad=pri, verificado=ver, nota=nota)
def sentido(w, e, atras=False):
    """creciente o decreciente si la vía es de la carretera; si no, incorporación."""
    r = next((r for r in VIAS if r in REFS[w["id"]]), None)
    if not r: return "incorporación"
    g = A_UTM(w["geometry"]); i = int(np.hypot(*(g-e).T).argmin()); a, b = g[max(i-1, 0)], g[min(i+1, len(g)-1)]
    return "creciente" if (EJE[r].proy(b)[0] >= EJE[r].proy(a)[0]) != atras else "decreciente"
DE_NODO = defaultdict(list); [DE_NODO[(q["lat"], q["lon"])].append(w) for w in VIARIO for q in w["geometry"]]
def limpio(t): return re.sub(r"\s+", " ", t or "").strip()
OSM = "OSM"
# 1. Hitos kilométricos: posición oficial del IGN
for r in VIAS:
    for k, (_, _, h) in sorted(EJE[r].hitos.items()): pon(f"ign:{h[0]}", "hito kilométrico", utm(h[4], h[3]), 60, "IGN", "B", "S-574" if k % 10 == 0 else "S-572", f"{r} {k}", "ambos", ll=(h[4], h[3]), nota="punto oficial; falta ver la señal y su lado")
# 2. Radares: lista oficial de la DGT
s = open("data/dgt/radares.xml", encoding="utf-8").read(); f = re.search(r"publicationTime>([^<]+)", s)[1]; L = [o for o in json.load(open("data/osm/radares.json", encoding="utf-8"))["elements"] if "lat" in o]
for b in re.split(r'(?=<_0:predefinedLocation id="GUID)', s)[1:]:
    g = lambda k: (re.search(f"<_0:{k}>([^<]*)", b) or [0, ""])[1]
    if g("roadNumber") in VIAS and "TERUEL" in b:
        la, lo = float(g("latitude")), float(g("longitude")); o = min(L, key=lambda o: math.dist(utm(o["lat"], o["lon"]), utm(la, lo))); d = math.dist(utm(o["lat"], o["lon"]), utm(la, lo)); pos = g("directionRelative") == "positive"
        pon("dgt:"+g("referencePointIdentifier"), "radar fijo", utm(la, lo), 60, "DGT y OSM" if d < 50 else "DGT", "A", "", o["tags"].get("maxspeed", "") if d < 50 else "", "creciente" if pos else "decreciente", fecha=f, ver="sí" if d < 50 else "no", nota=f"hacia {g('directionNamed')}; km oficial {float(g('referencePointDistance'))/1000:.3f}; límite según OSM", ll=(la, lo), estado="en servicio")
# 3. Elementos puntuales de OSM
SERV = {"fuel": "gasolinera", "hospital": "hospital", "place_of_worship": "iglesia o ermita", "restaurant": "bar o restaurante", "bar": "bar o restaurante", "fast_food": "bar o restaurante", "cafe": "bar o restaurante", "police": "policía", "bus_station": "estación de autobuses", "parking": "aparcamiento", "school": "colegio"}
def tipo(t):
    """tipo, código oficial, prioridad y distancia máxima a la carretera; None si no interesa."""
    h = t.get("highway")
    if h == "stop" or t.get("traffic_sign") == "ES:R2": return "stop", "R-2", "A", 45
    if h == "give_way" or t.get("traffic_sign") == "ES:R1": return "ceda el paso", "R-1", "A", 45
    if h == "crossing" or t.get("footway") == "crossing": return "paso de peatones", "", "B", 15
    if h == "traffic_signals": return "semáforo", "", "A", 20
    if h == "bus_stop" or t.get("public_transport") == "platform": return "parada de bus", "", "B", 40
    if h == "street_lamp": return "farola", "", "B", 20
    if h == "milestone": return "hito kilométrico", "S-572", "B", 20
    if t.get("traffic_calming") == "rumble_strip": return "bandas sonoras", "", "B", 15
    if t.get("traffic_calming"): return "badén", "", "B", 15
    if t.get("amenity") in SERV: return SERV[t["amenity"]], "", "B" if t["amenity"] == "fuel" else "C", 200 if t["amenity"] in ("fuel", "place_of_worship", "hospital") else 60
    if t.get("shop") in ("car_repair", "truck_repair", "tyres", "car", "agrarian"): return "taller o concesionario", "", "B", 120
    if t.get("tourism") in ("hotel", "motel", "hostel"): return "hotel", "", "B", 120
    if t.get("tourism") in ("viewpoint", "picnic_site"): return "mirador o merendero", "", "B", 200
    if t.get("tourism") == "artwork" or t.get("historic") == "memorial": return "escultura o monumento", "", "B", 80
    if t.get("historic") or t.get("ruins"): return "resto histórico", "", "B", 250
    if t.get("building") in ("church", "chapel"): return "iglesia o ermita", "", "B", 250
    if t.get("building") in ("silo",) or t.get("man_made") in ("silo", "storage_tank", "water_tower", "chimney", "reservoir_covered"): return "silo, depósito o chimenea", "", "B", 250
    if t.get("building") in ("industrial", "warehouse", "hangar"): return "nave", "", "B", 120
    if t.get("man_made") in ("tower", "mast", "communications_tower", "antenna"): return ("torre" if t.get("historic") or t["man_made"] == "tower" and "communication" not in t.get("tower:type", "") else "antena"), "", "B", 300
    if t.get("power") == "tower": return "torre eléctrica", "", "B", 120
    if t.get("power") == "pole": return "poste eléctrico", "", "C", 60
    if t.get("power") in ("substation", "transformer"): return "transformador", "", "C", 80
    if t.get("natural") == "tree": return "árbol singular", "", "C", 25
    if t.get("natural") == "water" or t.get("landuse") in ("reservoir", "basin"): return "balsa o lago", "", "C", 200
    if t.get("highway") in ("rest_area", "services"): return "área de descanso", "", "B", 200
def nombre(t): return limpio(t.get("name") or t.get("bridge:name") or t.get("brand") or "")
VISTOS = set()
for k in ("inv_nodos", "inv_zonas", "inv_lineas"):
    for o in lee(k):
        t = o.get("tags", {}); q = tipo(t); i = f"osm:{o['type'][0]}{o['id']}"
        if not q or i in VISTOS or t.get("amenity") == "parking" and not t.get("name"): continue
        VISTOS.add(i); g = [(o["lat"], o["lon"])] if "lat" in o else [(p["lat"], p["lon"]) for p in o.get("geometry") or [p for m in o.get("members", []) for p in m.get("geometry") or []] if p]
        if not g: continue
        i0, dm = cerca(g); c = g[i0]
        if dm > q[3]: continue
        sen = ""; W = DE_NODO.get(c, []) if q[0] in ("stop", "ceda el paso", "semáforo") else []
        if W:
            w = next((w for w in W if any(r in REFS[w["id"]] for r in VIAS)), W[0]); d = t.get("direction") or t.get("traffic_signals:direction")
            if not any(r in REFS[w["id"]] for r in VIAS): sen = "incorporación"
            elif d in ("forward", "backward") or w["tags"].get("oneway") == "yes": sen = sentido(w, np.array(utm(*c)), d == "backward")
        n = nombre(t); priv = q[0] in ("gasolinera", "taller o concesionario", "hotel", "bar o restaurante", "nave")
        pon(i, q[0], utm(*c), q[3], OSM, q[2], q[1], "" if q[1] else n, sen, fecha=o.get("timestamp", ""), ll=c, nota="nombre real: en el mod va ficticio" if priv and n else limpio(t.get("traffic_sign", "")) if not q[1] else "")
# 4. Límites deducidos: donde cambia el límite tiene que haber una señal
CON = {}
for w in VIARIO:
    g = A_UTM(w["geometry"]); t = w["tags"]
    for r in VIAS:
        if r in REFS[w["id"]] and dentro(TERMINO, g[len(g)//2]):
            a, b = EJE[r].proy(g[0])[0], EJE[r].proy(g[-1])[0]; CON.setdefault(r, []).append((min(a, b), max(a, b), t, a <= b, w))
for r, L in CON.items():
    for sube in (True, False):
        U = []
        for a, b, t, d, w in L:
            if t.get("junction") or b-a < 5: continue
            if t.get("oneway") == "yes" and d != sube: continue
            v = t.get("maxspeed:forward" if d == sube else "maxspeed:backward") or t.get("maxspeed")
            if v: U.append((a, b, v, w))
        U.sort(key=lambda u: u[0] if sube else -u[1])
        for u, v in zip(U, U[1:]):
            if u[2] != v[2] and abs((v[0]-u[1]) if sube else (u[0]-v[1])) < 60:
                x = v[0] if sube else v[1]; i = min(range(len(EJE[r].s)), key=lambda i: abs(EJE[r].s[i]-x)); e = [np.interp(x, EJE[r].s, EJE[r].p[:, j]) for j in (0, 1)]
                q = min(v[3]["geometry"], key=lambda q: math.dist(utm(q["lat"], q["lon"]), e))
                pon(f"osm:lim{v[3]['id']}{'c' if sube else 'd'}", "límite de velocidad", e, 60, OSM, "A", "R-301", v[2], "creciente" if sube else "decreciente", "derecha" if sube else "izquierda", v[3].get("timestamp", ""), ll=(q["lat"], q["lon"]), nota=f"pista: deducida de que el límite pasa de {u[2]} a {v[2]}")
# 5. Destinos, rotondas, puentes y cruces
for w in VIARIO:
    t = w["tags"]; g = w["geometry"]; d = t.get("destination") or t.get("destination:forward"); R = t.get("destination:ref", "")
    if d: pon(f"osm:dest{w['id']}", "orientación", utm(g[0]["lat"], g[0]["lon"]), 60, OSM, "A", "", (f"{d}{' ('+R+')' if R else ''}").replace(";", " / "), sentido(w, np.array(utm(g[0]["lat"], g[0]["lon"]))), fecha=w.get("timestamp", ""), ll=(g[0]["lat"], g[0]["lon"]), nota="pista: destinos del ramal; falta el cartel, su código y las distancias")
ROT = []
for w in VIARIO:
    if w["tags"].get("junction") == "roundabout":
        p = A_UTM(w["geometry"]); c = next((c for c in ROT if min(np.hypot(*(np.vstack(c["p"])-x).T).min() for x in p) < 6), None)
        c["p"].append(p) if c else ROT.append({"p": [p], "w": w, "g": []}); (c or ROT[-1])["g"] += [(q["lat"], q["lon"]) for q in w["geometry"]]
def centro(c): q = np.array(c["g"]); return np.array(utm(*((q.min(0)+q.max(0))/2)))
def radio(c): return float(np.hypot(*(np.vstack(c["p"])-centro(c)).T).mean())
ROT.sort(key=radio, reverse=True); U = []
for c in ROT:   # el carril interior o un trozo suelto es la misma rotonda
    if not any(math.dist(centro(c), centro(u)) < radio(u) for u in U): U.append(c)
ROT = U
ART = [f for f in F.values() if f["tipo"] == "escultura o monumento"]
for c in ROT:
    q = np.array(c["g"]); ll = (q.min(0)+q.max(0))/2; e = utm(*ll); P = np.vstack(c["p"]); D = float(2*np.hypot(*(P-e).T).mean()); a = [x["texto"] or "escultura" for x in ART if math.dist(utm(x["lat"], x["lon"]), e) < D/2]
    pon(f"osm:rot{c['w']['id']}", "rotonda", e, D/2+25, OSM, "A", "", c["w"]["tags"].get("name", ""), "ambos", "calzada", c["w"].get("timestamp", ""), ll=ll, nota=f"diámetro {D:.0f} m; centro: {', '.join(a) if a else 'sin dato'}")
PUE = {}
for w in VIARIO:
    if w["tags"].get("bridge") or w["tags"].get("tunnel"):
        g = w["geometry"]; p = A_UTM(g); m = g[len(g)//2]; propio = any(r in REFS[w["id"]] for r in VIAS)
        n = f"{np.hypot(*np.diff(p, axis=0).T).sum():.0f} m; " + ("la carretera va por encima" if propio and w["tags"].get("bridge") else "la carretera va por dentro" if propio else "cruza por encima: medir gálibo" if w["tags"].get("bridge") else "el camino cruza por debajo")
        pon(f"osm:pue{w['id']}", "puente" if w["tags"].get("bridge") else "túnel" if propio else "paso inferior", utm(m["lat"], m["lon"]), 15 if propio else 30, OSM, "B", "", nombre(w["tags"]), "ambos", "calzada", w.get("timestamp", ""), ll=(m["lat"], m["lon"]), nota=n)
NOD = {}
for w in VIARIO:
    if any(r in REFS[w["id"]] for r in VIAS):
        for q in w["geometry"]: NOD[(q["lat"], q["lon"])] = w
CEDA = np.array([utm(f["lat"], f["lon"]) for f in F.values() if f["tipo"] in ("stop", "ceda el paso")])
for w in VIARIO:
    if any(r in REFS[w["id"]] for r in VIAS): continue
    g = w["geometry"]
    for q in (g[0], g[-1]):
        if (q["lat"], q["lon"]) in NOD and NOD[(q["lat"], q["lon"])]["tags"].get("junction") != "roundabout":
            e = utm(q["lat"], q["lon"]); m = np.hypot(*(CEDA-e).T).min() < 40
            pon(f"osm:cru{w['id']}{'a' if q is g[0] else 'b'}", "cruce", e, 15, OSM, "B", "", nombre(w["tags"]) or w["tags"].get("ref", ""), "", "", w.get("timestamp", ""), ll=(q["lat"], q["lon"]), nota="con stop o ceda en OSM" if m else "sin stop ni ceda en OSM: mirar cuál hay")
# 6. Elementos largos: el punto es el más cercano a la carretera, y la longitud va en la nota
def corta(a, b, c, d):
    r, s = b-a, d-c; k = r[0]*s[1]-r[1]*s[0]
    if k == 0: return None
    t, u = ((c-a)[0]*s[1]-(c-a)[1]*s[0])/k, ((c-a)[0]*r[1]-(c-a)[1]*r[0])/k
    return a+r*t if 0 <= t <= 1 and 0 <= u <= 1 else None
BAR = {"guard_rail": ("quitamiedos", "B", 20), "jersey_barrier": ("barrera de hormigón", "B", 20), "wall": ("muro", "B", 25), "retaining_wall": ("muro", "B", 25), "fence": ("valla", "C", 20), "hedge": ("seto", "C", 20)}
for o in lee("inv_lineas"):
    t = o.get("tags", {}); g = [q for q in o.get("geometry") or [] if q]
    if len(g) < 2 or o["type"] != "way": continue
    p = A_UTM(g); L = np.hypot(*np.diff(p, axis=0).T).sum()
    if t.get("barrier") in BAR:
        n, pri, tope = BAR[t["barrier"]]; i = int(TODAS.query(p)[0].argmin()); pon(f"osm:w{o['id']}", n, p[i], tope, OSM, pri, fecha=o.get("timestamp", ""), ll=(g[i]["lat"], g[i]["lon"]), nota=f"{L:.0f} m de largo en total")
    n = "línea eléctrica" if t.get("power") in ("line", "minor_line") else "cauce" if t.get("waterway") in ("river", "stream", "canal", "ditch", "drain") else "paso de ferrocarril" if t.get("railway") else None
    if n:
        for r in VIAS:
            E = EJE[r].p; m = (E[1:].max(0) > -1).all() and np.flatnonzero((np.maximum(E[:-1], E[1:])[:, 0] >= p[:, 0].min()) & (np.minimum(E[:-1], E[1:])[:, 0] <= p[:, 0].max()) & (np.maximum(E[:-1], E[1:])[:, 1] >= p[:, 1].min()) & (np.minimum(E[:-1], E[1:])[:, 1] <= p[:, 1].max()))
            for j in m if m is not False else []:
                for a, b, ga in zip(p, p[1:], g):
                    x = corta(E[j], E[j+1], a, b)
                    if x is not None:
                        u = np.hypot(*(x-a))/max(np.hypot(*(b-a)), .01); gb = g[[id(z) for z in g].index(id(ga))+1]
                        pon(f"osm:x{o['id']}-{r}", n, x, 12, OSM, "B" if n == "línea eléctrica" or t.get("waterway") == "river" else "C", "", nombre(t), "ambos", "cruza", o.get("timestamp", ""), ll=(ga["lat"]+u*(gb["lat"]-ga["lat"]), ga["lon"]+u*(gb["lon"]-ga["lon"])), nota={"railway": "vía"}.get(t.get("railway"), t.get("railway", "")) if t.get("railway") else f"{t.get('voltage', '')} V".strip() if t.get("voltage") else t.get("waterway", ""))
# 7. Cultivos: qué hay a 40 m de la carretera, cada 50 m y a cada lado
USO = {"farmland": "campo de labor", "orchard": "frutales u olivos", "vineyard": "viña", "forest": "pinar o bosque", "meadow": "prado", "scrub": "monte bajo", "wood": "pinar o bosque", "grass": "hierba", "industrial": "zona industrial", "residential": "zona de casas", "farmyard": "granja", "quarry": "cantera", "grassland": "hierba", "heath": "monte bajo", "greenhouse_horticulture": "invernaderos", "commercial": "zona comercial", "retail": "zona comercial"}
Z = []
for o in lee("inv_zonas")+lee("inv_lineas"):
    t = o.get("tags", {}); u = t.get("landuse") if t.get("landuse") in USO else t.get("natural")
    if u in USO:
        A = [A_UTM(o["geometry"])] if o.get("geometry") else [A_UTM(m["geometry"]) for m in o.get("members", []) if m.get("geometry")]
        if A: V = np.vstack(A); Z.append((V.min(0), V.max(0), A, USO[u]+(f" ({t['trees'].replace('_trees','').replace('olive','olivo').replace('almond','almendro')})" if t.get("trees") else ""), abs(np.ptp(V, axis=0).prod()), o.get("timestamp", "")))
Z.sort(key=lambda z: z[4]); ZA, ZB = np.array([z[0] for z in Z]), np.array([z[1] for z in Z])
from tierra import inversa
for r in VIAS:
    E = EJE[r]
    for lado, sg in (("derecha", 1), ("izquierda", -1)):
        pr = None
        for x in np.arange(25, E.s[-1], 50):
            e = np.array([np.interp(x, E.s, E.p[:, j]) for j in (0, 1)]); e2 = np.array([np.interp(x+5, E.s, E.p[:, j]) for j in (0, 1)]); v = e2-e; v = v/max(np.hypot(*v), .01); q = e+np.array([v[1], -v[0]])*40*sg
            if PROPIO[r].query(e)[0] > 20: pr = None; continue
            u = next(((Z[i][3], Z[i][5]) for i in np.flatnonzero(((ZA <= q) & (ZB >= q)).all(1)) if dentro(Z[i][2], q)), None)
            if u and pr and pr["texto"] == u[0]: pr["n"] += 50; pr["nota"] = f"{pr['n']} m seguidos junto a la carretera"; continue
            pr = None
            if u:
                i = f"osm:uso-{r}-{int(x)}{lado[0]}"; pon(i, "cultivo o terreno", e, 20, OSM, "C", "", u[0], "", lado, u[1], ll=inversa(*e), nota="50 m seguidos junto a la carretera"); pr = F.get(i)
                if pr: pr["n"] = 50
for f in F.values(): f.pop("n", None)
# 8. Edificios en ruina según Catastro
z = zipfile.ZipFile("data/grande/catastro/44013.zip"); s = z.read(next(n for n in z.namelist() if n.endswith("building.gml"))).decode("utf-8")
for b in s.split("<gml:featureMember>")[1:]:
    if "conditionOfConstruction>ruin" in b:
        p = np.array(re.search(r"<gml:posList[^>]*>([^<]+)", b)[1].split(), float).reshape(-1, 2).mean(0); i = re.search(r"localId>([^<]+)", b)[1]
        pon("cat:"+i, "ruina", p, 120, "Catastro", "B", fecha=(re.search(r"beginLifespanVersion>([^<]+)", b) or [0, ""])[1], ll=inversa(*p), estado="ruina")
# Un hito visto en OSM junto al punto oficial confirma que la señal está; el radar lleva su km oficial
for i in [i for i, f in F.items() if f["tipo"] == "hito kilométrico" and i.startswith("osm")]:
    f = F[i]; o = next((g for j, g in F.items() if j.startswith("ign") and math.dist(utm(g["lat"], g["lon"]), utm(f["lat"], f["lon"])) < 40), None)
    if o: o.update(fuente="IGN y OSM", verificado="sí", nota="señal vista en OSM junto al punto oficial"); F.pop(i)
for f in F.values():
    if f["tipo"] == "radar fijo": f["pk"] = re.search(r"oficial ([\d.]+)", f["nota"])[1]
# 9. Señales vistas en vídeos de YouTube (scripts/inventario/videos.py)
from videos import filas
for f in filas(EJE, dentro, TERMINO, CAMPOS)[0]: F[f["id"]] = f
VISTOS_YT = [("N-211", k) for k in (234, 240, 248, 250)]+[("N-232", k) for k in (131, 134, 140)]
for f in F.values():
    if f["id"].startswith("ign:") and tuple([f["carretera"], round(float(f["pk"]))]) in VISTOS_YT: f.update(verificado="sí", fuente="IGN y YouTube" if f["verificado"] == "no" else f["fuente"]+" y YouTube", nota="punto oficial, y el hito se ve en el vídeo", estado="en servicio")
# 10. Lo comprobado por Rubén manda sobre todo lo anterior
if os.path.exists("data/inventario_campo.csv"):
    for f in csv.DictReader(open("data/inventario_campo.csv", encoding="utf-8")): F.setdefault(f["id"], dict.fromkeys(CAMPOS, "")).update({k: v for k, v in f.items() if k in CAMPOS and v})
R = sorted(F.values(), key=lambda f: (f["carretera"], float(f["pk"] or 0), f["id"]))
def precision():
    """Se quita cada hito del IGN, se recalcula su km con los demás y se compara. Devuelve carretera, km y error en metros."""
    return [(r, k, abs(k-float(np.interp(x, [a for a, _ in EJE[r].K if a != x], [b for a, b in EJE[r].K if a != x])))*1000) for r in VIAS for x, k in EJE[r].K[1:-1]]
if __name__ == "__main__":
    with open("data/inventario.csv", "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, CAMPOS); w.writeheader(); w.writerows(R)
    for r in VIAS: e = EJE[r]; print(r, "hitos", [k for _, k in e.K], "descartados", e.malos, "km dentro:", round(sum(1 for x in np.arange(0, e.s[-1], 50) if dentro(TERMINO, [np.interp(x, e.s, e.p[:, j]) for j in (0, 1)]) and PROPIO[r].query([np.interp(x, e.s, e.p[:, j]) for j in (0, 1)])[0] < 20)*.05, 1))
    P = precision()
    for r in VIAS:
        d = [e for q, _, e in P if q == r]
        if d: print("pk", r, len(d), "hitos; error mediano", round(np.median(d)), "m; más de 100 m:", [(k, round(e)) for q, k, e in P if q == r and e > 100])
    T = defaultdict(lambda: defaultdict(int)); [T[(f["prioridad"], f["tipo"])].__setitem__(f["carretera"], T[(f["prioridad"], f["tipo"])][f["carretera"]]+1) for f in R]
    print(len(R)); [print(k, dict(v)) for k, v in sorted(T.items())]
