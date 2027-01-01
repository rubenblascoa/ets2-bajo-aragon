"""Lo que llena las calles (decision 031): coches aparcados, farolas, contenedores, bancos, terrazas, señales, gente, parches y suciedad, con objetos del juego base e Iberia.
Densidad medida en las ciudades de SCS (ba11 calles). Sitios supuestos salvo stops, cedas, pasos, paradas y bares, que salen de OpenStreetMap (ODbL).
Regla: nada pisa un carril ni atraviesa una casa. -> salida/replica/mobiliario.json   Uso: python scripts/replica/mobiliario.py   (despues de suelo_real.py)"""
import collections, json, sys
import numpy as np
sys.path[:0] = ["scripts/replica"]; import servicios
from scipy.spatial import cKDTree
sys.path[:0] = ["scripts/replica"]; import escena as e, gasolineras
RED = json.load(open("salida/replica/red_ciudad.json", encoding="utf-8")); CENTRO = np.array([z["centro"][:2] for z in RED["piezas"]]); TC = cKDTree(CENTRO); ROT = {z["t"] for z in RED["piezas"] if z["rot"]}
FONDO, COCHE = 2.15, 5.7                                             # ancho de la franja de aparcamiento y sitio de cada coche
izq = lambda d: np.column_stack([-d[:, 1], d[:, 0]])
def paso(v, h=1.):
    """La calle cada metro: puntos, rumbo y distancia desde el principio."""
    p = np.array(v["p"])[:, :2]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; f = np.arange(0, s[-1], h); q = np.column_stack([np.interp(f, s, p[:, 0]), np.interp(f, s, p[:, 1])]); g = np.gradient(q, axis=0) if len(q) > 1 else np.array([v["d"][0]]*len(q), float); return q, g/(np.hypot(*g.T)[:, None]+1e-9), f, s[-1]
_P = [paso(v) for v in RED["vias"]]; _q = np.vstack([p[0] for p in _P]); _w = np.concatenate([np.full(len(p[0]), v["w"]/2) for v, p in zip(RED["vias"], _P)]); _i = np.concatenate([np.full(len(p[0]), i) for i, p in enumerate(_P)]); TV = cKDTree(_q)
def libre(p, r, menos=-1):
    """Distancia minima al borde de cualquier calle menos r: positiva, el objeto no la pisa."""
    d, k = TV.query(p, k=12); d = d-_w[k]; d[_i[k] == menos] = 99.; return d.min(-1)-r
def casa(p): j = np.clip(e.px(p, .5), 0, (2*e.LX-1, 2*e.LY-1)); return e.DE[j[..., 1], j[..., 0]]
CRUZA = np.array([q for q, t in e.NOD if t["highway"] == "crossing"]); TX = cKDTree(CRUZA)
def bahias():
    """Franjas para aparcar junto a la calzada, donde hay casas cerca y aun queda acera: (calle, lado, puntos del eje de la franja, rumbo)."""
    o = []
    for i, (v, (q, d, f, L)) in enumerate(zip(RED["vias"], _P)):
        if v["hw"] not in ("residential", "tertiary", "secondary", "living_street") or L < 34 or v["w"] < 3.4: continue
        for lado in (1, -1):
            n = izq(d)*lado; m = v["w"]/2; c = q+n*(m+FONDO/2-.05); b = q+n*(m+FONDO)
            ok = (casa(b) > 1.35) & (casa(b) < 13) & (casa(c) > 1.5) & (f > 9) & (f < L-9) & (libre(c, FONDO/2+.4, i) > 0) & (TX.query(c)[0] > 7) & (TC.query(c)[0] > 13) & (e.rad(c) < 1270)
            ok &= servicios.libra(c, 6.)
            for g in gasolineras.G.values(): ok &= np.hypot(*(c-g["techos"][0][:2]).T) > 38
            k = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0])).reshape(-1, 2)
            for a, z in k:
                if z-a >= 2*COCHE: o.append((i, lado, c[a:z], d[a:z]))
    return o
def sentido(p, g, un, t):
    """Hacia donde circula quien ve esta señal de OSM."""
    if t.get("direction") in ("forward", "backward"): return g*(1 if t["direction"] == "forward" else -1)
    if un: return g
    c = CENTRO[TC.query(p)[1]]-p; return g if g@c >= 0 else -g
def main():
    from suelo_real import altura, ALZA, BORDE
    import tiendas
    Z = np.load("salida/replica/alturas.npy"); F = np.load("salida/replica/campos.npy", mmap_mode="r"); az = np.random.default_rng(31); O = []; n = collections.Counter(); T = [np.zeros((0, 2))]
    campo = lambda k, p: float(F[k, int(np.clip(round(p[1]-e.X0[1]), 0, e.LY)), int(np.clip(round(p[0]-e.X0[0]), 0, e.LX))])
    acera = lambda p: campo(5, p) < 0 < campo(4, p) and campo(0, p) > .3 or campo(3, p) < 0 < campo(0, p)
    def cae(p):
        """Altura y normal del suelo bajo un punto."""
        h = lambda a, b: float(altura(Z, (np.asarray(p)+(a, b))[None])[0]); u = np.array([h(-1.2, 0)-h(1.2, 0), h(0, -1.2)-h(0, 1.2), 2.4]); return h(0, 0), u/np.linalg.norm(u)
    def pon(que, clase, tok, p, f, look="default", var="default", r=3., inclina=False, sube=None, plantilla=None, alza=0.):
        z, u = cae(p); s = (ALZA+(BORDE if campo(0, p) > 0 else 0)) if sube is None else sube
        O.append(dict(c=clase, t=tok, l=look, v=var, p=[round(float(a), 3) for a in (*p, z+s)], f=[round(float(a), 4) for a in f], u=[round(float(a), 4) for a in (u if inclina else (0, 0, 1))], r=r, **(dict(m=plantilla) if plantilla else {}))); O[-1]["p"][2] = round(O[-1]["p"][2]+alza, 3); n[que] += 1
    ocupa = []                                                       # lo que ya hay en la acera, para no poner dos cosas en el mismo sitio
    def cabe(p, r): return all((p[0]-a)**2+(p[1]-b)**2 > (r+c)**2 for a, b, c in ocupa[-400:])
    B = bahias(); conB = collections.defaultdict(list); aparc = 0
    for i, lado, c, d in B:
        conB[i, lado].append(c); N = int(len(c)//COCHE); hueco = int(az.integers(N)) if N > 4 and (len(c) > 60 or az.random() < .35) else -1; llena = az.uniform(.55, .92)
        for k in range(N):
            j = int((k+.5)*len(c)/N); p, g = c[j], d[j]*(1 if RED["vias"][i]["un"] > 0 or lado < 0 else -1); fuera = np.array([-d[j][1], d[j][0]])*lado; aparc += 1
            if k == hueco:                                           # sitio de los contenedores: resto, envases y papel
                for a, look in ((-1.75, "default"), (0, "yellow"), (1.75, "blue")): pon("contenedor", "S", "dlc_ibe_4", p+d[j]*a+fuera*.2, fuera, look, "closed", 2.)
                if az.random() < .5: pon("basura", "M", "blke_15", p-fuera*.1, d[j], r=3, inclina=True, sube=ALZA+.01)
            elif az.random() < llena: pon("coche", "M", "1097" if az.random() < .6 else "1206", p+fuera*az.uniform(-.08, .12)+d[j]*az.uniform(-.3, .3), g*(1 if az.random() < .93 else -1), r=4, inclina=True, sube=ALZA)
    enB = cKDTree(np.vstack([b[2] for b in B]))
    for i, (v, (q, d, f, L)) in enumerate(zip(RED["vias"], _P)):
        m = v["w"]/2; urb = casa(q).min() < 25 and v["hw"] not in ("trunk", "trunk_link", "unclassified") or v["hw"] == "secondary"; ancha = v["hw"] in ("secondary", "tertiary") and v["w"] > 6
        if any(v["aire"]) or not urb: continue
        # farolas: cada 24-30 m; en las avenidas, altas y a los dos lados
        cada = 30. if ancha else 25.
        for lado in ((1, -1) if ancha else (1 if i % 2 else -1,)):
            for s in np.arange(7+(cada/2 if lado < 0 else 0), L-5, cada):
                for ds in (0, 2, -2, 4, -4):
                    j = int(np.clip(s+ds, 0, len(q)-1)); nn = np.array([-d[j][1], d[j][0]])*lado; p = q[j]+nn*(m+.55)
                    if enB.query(p)[0] < FONDO/2+.9: p = q[j]+nn*(m+FONDO+.45)
                    if casa(p) < .45 or libre(p, .3) < 0 or campo(0, p) < .15 or TX.query(p)[0] < 2.5 or not cabe(p, .5): continue
                    tok = "ibe_0u004" if ancha else "ibe_0v001" if v["w"] > 4 else "ibe_0m001"; x = nn if tok != "ibe_0v001" else -nn      # el brazo de la 04 sale hacia -X; el de la 06, hacia +X
                    pon("farola", "S", tok, p, (-x[1], x[0]), r=13 if ancha else 6); ocupa.append((*p, .5)); break
        for s in np.arange(12., L-6, 34.):                           # sumideros junto al bordillo
            j = int(s); lado = 1 if (int(s)//34) % 2 else -1; nn = np.array([-d[j][1], d[j][0]])*lado; pon("sumidero", "M", "ibe_08025", q[j]+nn*(m-.45), d[j], var=f"square{1+j % 4}", r=2, inclina=True, sube=ALZA+.012)
        for s in np.arange(az.uniform(5, 40), L-6, 47.):             # parches y grietas del asfalto
            j = int(s); p = q[j]+izq(d[j:j+1])[0]*az.uniform(-.5, .5)*m; g = d[j]; h = [abs(cae(p+g*a)[0]-cae(p)[0]-a*(cae(p+g)[0]-cae(p-g)[0])/2) for a in (-2.6, 2.6)]
            if max(h) > .03: continue                                # en un cambio de rasante, una lamina plana se hundiria
            if az.random() < .6: pon("parche", "M", "dlc_balt_235", p, g, var=f"var{az.integers(1, 7)}", r=4, inclina=True, sube=ALZA+.012)
            else: pon("grieta", "M", "dlc_balt_236", p, (-g[1], g[0]), look=("dark", "middle")[int(az.integers(2))], var=f"var{az.integers(1, 16)}", r=5, inclina=True, sube=ALZA+.012)
        for lado in (1, -1):                                         # acera ancha: bancos, macetas y papeleras; y gente
            for s in np.arange(10+az.uniform(0, 12), L-8, 21.):
                j = int(s); nn = np.array([-d[j][1], d[j][0]])*lado; base = m+(FONDO if enB.query(q[j]+nn*(m+1))[0] < 2 else 0); p = q[j]+nn*(base+1.)
                if casa(p) < 1.6 or not acera(p) or libre(p, .9) < 0 or not cabe(p, 1.6) or TX.query(p)[0] < 4: continue
                r = az.random(); ocupa.append((*p, 1.2))
                if casa(p) > 2.6 and r < .30: pon("banco", "M", "dlc_balt_605", p, (-nn[1], nn[0]), var="dark_brown" if i % 2 else "light_brown", r=3)
                elif r < .48: pon("maceta", "M", "ok_1000k", p, d[j], look="black", var=("pink", "redyell", "small")[int(az.integers(3))], r=2)
                elif r < .72: pon("papelera", "M", "ibe_0w00d", p, nn, r=2)
                elif r < .90 and casa(p) > 2: pon("gente", "M", ("1068", "1069", "1070")[int(az.integers(3))], p+nn*.6, d[j]*(1 if az.random() < .5 else -1), r=4)
        # señales en las bocas: rotonda y ceda al entrar en un anillo; prohibido en el final de las de sentido unico
        for ini in (True, False):
            t = v["a"] if ini else v["b"]; j = 0 if ini else len(q)-1; s = -d[j] if ini else d[j]; der = np.array([s[1], -s[0]])
            if t is None: continue
            entra = not v["un"] or (v["un"] > 0) != ini
            if t in ROT and entra and L > 14:
                for tok, a in (("ibe_45", 2.5), ("ibe_68", 9.)):
                    p = q[int(np.clip(j+(a if ini else -a), 0, len(q)-1))]+der*(m+.6)
                    if casa(p) > .4 and libre(p, .35) > 0 and campo(0, p) > .1: pon("señal", "S", tok, p, s, r=4); ocupa.append((*p, .5))
            if v["un"] > 0 and not ini and t not in ROT and v["hw"] in ("residential", "tertiary", "living_street") and L > 20:
                p = q[-2]+izq(d[-1:])[0]*(m+.5)                      # la ve quien quisiera entrar al reves, a su derecha
                if casa(p) > .4 and libre(p, .3) > 0 and campo(0, p) > .1: pon("señal", "S", "ibe_72", p, -d[-1], r=4); ocupa.append((*p, .5))
    V = [v for v in e.VIAS if v["hw"] not in ("pedestrian", "track") and len(v["q"]) > 1]
    for p, t in e.NOD:
        if e.rad(p) > 1280: continue
        c, k = min((np.hypot(*(v["q"]-p).T).min(), k) for k, v in enumerate(V))
        if c > 6: continue
        v = V[k]; k = int(np.hypot(*(v["q"]-p).T).argmin()); g = v["g"][k]; o = v["q"][k]; w = max(float(v["m"][k]), float(_w[TV.query(o)[1]]))
        for s in ((g, -g) if t["highway"] == "crossing" and not v["un"] else (sentido(p, g, v["un"], t),)):
            der = np.array([s[1], -s[0]]); a = -3. if t["highway"] == "crossing" else -.6
            for lat in (.55, 1., 2.7, 1.8):
                x = o+s*a+der*(w+lat)
                if casa(x) > .35 and libre(x, .3) > 0 and campo(0, x) > .1 and cabe(x, .5): pon("señal", "S", {"crossing": "ibe_40", "stop": "ibe_73", "give_way": "ibe_68"}[t["highway"]], x, s, r=4); ocupa.append((*x, .5)); break
    import senales; senales.poner(RED, pon, lambda p, r: casa(p) > r and libre(p, r-.05) > 0 and campo(0, p) > .1 and cabe(p, r), ocupa)
    for x in e.J("data/osm/inv_nodos.json"):                         # paradas de autobus
        if x["tags"].get("highway") != "bus_stop": continue
        p = e.ll(x["lat"], x["lon"]); c, k = TV.query(p)
        if e.rad(p) > 1270 or c > 14: continue
        nn = (p-_q[k])/max(c, 1e-6); d = np.array([-nn[1], nn[0]]); a = _q[k]+nn*(_w[k]+2.2); b = _q[k]+nn*(_w[k]+.6)
        if casa(a) > 1.3 and libre(a, 1.) > 0: pon("marquesina", "M", "ibe_11008", a, nn, var="es1", r=5)
        elif casa(b) > .4: pon("parada", "S", "ibe_1401o", b, d, r=4)
    BARES = "Venecia|Santa Bárbara|Hua Long|Restaurante Meseguer|Bar La Tertulia|Bar Angelus|La Bodega|Bar París|La Lola|Empeltre|La Chesita|La Parrilla|Los Álamos|Food Station & Shakes|Telepizza".split("|")
    for (ax, ay, bx, by), L in tiendas.PARED.items():                # terrazas delante de los bares de verdad
        d = np.array([bx-ax, by-ay]); d /= np.hypot(*d); f = np.array([d[1], -d[0]])
        for u, w, h, i, *_ in L:
            if tiendas.T[i]["rotulo"] not in BARES: continue
            col = ("default", "green", "brown", "red", "blue")[i % 5]
            for a in (-3.6, 0, 3.6):
                for h in (3.2, 2.2, 5.):
                    p = np.array([ax, ay])+d*(u+a)+f*h
                    if casa(p) > 1.5 and acera(p) and libre(p, 1.4) > 0 and cabe(p, 1.5): pon("terraza", "M", "ibe_09014", p, d, col, f"var{1+int(a+4)%5}", r=4); ocupa.append((*p, 1.6)); break
    mal = [o for o in O if o["t"] not in ("ibe_08025", "dlc_balt_235", "dlc_balt_236", "blke_15") and (libre(np.array(o["p"][:2]), 0.) < 0 or casa(np.array(o["p"][:2])) <= 0)]
    if len(mal) > 10: print("MAL, pisan calle o casa:", len(mal), mal[:3])
    else:                                                            # unos pocos en esquinas raras: se quitan; si son muchos, es un fallo de colocacion
        for o in mal: O.remove(o)
        print("quitados por pisar calle o casa:", len(mal)); mal = []
    km = sum(p[3] for v, p in zip(RED["vias"], _P) if v["hw"] not in ("trunk", "trunk_link", "unclassified"))/1000
    json.dump(O, open("salida/replica/mobiliario.json", "w", encoding="utf-8"), ensure_ascii=False); print(len(O), "objetos en", round(km, 1), "km de calle:", round(len(O)/km), "por km;", dict(n), ";", len(B), "franjas,", aparc, "plazas"); return bool(mal)
if __name__ == "__main__": sys.exit(main())
