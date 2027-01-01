"""Servicios de Alcañiz donde estan de verdad: talleres, garaje, aparcamiento de camiones y empresas de carga (nombres ficticios del juego).
Sitios y explanadas, medidos en la ortofoto PNOA (CC BY 4.0 scne.es). Un punto es (tipo, este, norte, hacia donde mira el camion en grados; 0 = este, 90 = norte).
Visto en 219 empresas y 7 garajes de SCS (ba11 servicios): en carga y descarga dificil el camion mira a la salida; en la facil, hacia dentro.
Uso: python scripts/replica/servicios.py   -> salida/replica/servicios.json"""
import json, sys, numpy as np
sys.path[:0] = ["scripts/replica"]
def calle(p, q, w):                                                 # tira asfaltada de p a q
    p, q = np.array(p, float), np.array(q, float); d = q-p; c = (p+q)/2; return float(c[0]), float(c[1]), float(np.degrees(np.arctan2(d[1], d[0]))), float(np.hypot(*d))+w*.6, w
S = {
 "garaje": dict(nota="patio de camiones de la rotonda de Gaibar", suelo=[(-782, 215, 40, 34, 34)], puntos=[("GaragePoint", -797, 222, -50), ("BuyPoint", -782, 205, 130), ("TrailerSpawn", -789, 221, -50), ("GasStation", -775, 215, 40)]),
 "taller": dict(nota="Talleres Gaibar", suelo=[(-823, 174, 90, 16, 16)], puntos=[("ServiceStation", -823, 171, 90)]),
 "taller_sur": dict(nota="Renault, ronda sur", suelo=[(553, -1097, -41, 40, 18)], puntos=[("ServiceStation", 553, -1097, 139)]),
 "camiones": dict(nota="explanada de la avenida de Zaragoza", suelo=[(-1669, 229, -10, 46, 32), calle((-1703, 238), (-1680, 232), 11)], puntos=[("Parking", -1674, 236, 180), ("Parking", -1664, 222, 180)]),
 "autobuses": dict(nota="estacion de autobuses, avenida Maestrazgo", suelo=[(407.9, -887.4, -46.6, 35, 24), calle((421, -903), (423, -936), 13)], puntos=[]),
 "supercesta": dict(empresa="supercesta", nota="muelle trasero del hipermercado", suelo=[(-1960, -80, 0, 72, 32), calle((-1968, 88), (-1934, -66), 14)],
   puntos=[("CompanyPoint", -1934, -82, 0), ("UnloadEasy", -1939, -48, -76), ("UnloadMedium", -1962, -72, 0), ("UnloadHard", -1984, -76, 0), ("Trailer", -1962, -80, 0), ("Trailer", -1962, -88, 0)]),
 "log_atlan": dict(empresa="log_atlan", nota="nave blanca del oeste", suelo=[(-2078, -43, 17, 64, 40), calle((-2065, 74), (-2050, 0), 12), calle((-2050, 0), (-2046, -40), 14)],
   puntos=[("CompanyPoint", -2076, -44, 0), ("UnloadEasy", -2062, -46, 197), ("UnloadMedium", -2086.2, -28.9, -70), ("UnloadHard", -2093.7, -31.6, -70), ("Trailer", -2078.7, -26.2, -70), ("Trailer", -2071.2, -23.5, -70)]),
 "domdepo": dict(empresa="domdepo", nota="almacen de materiales", suelo=[(-1740, 275, -60, 30, 34)],
   puntos=[("CompanyPoint", -1740, 275, 30), ("UnloadEasy", -1729, 281, -60), ("UnloadMedium", -1744, 274, 30), ("UnloadHard", -1748, 281, 30), ("Trailer", -1740, 267, 30)])}
def suelos(): return [r for s in S.values() for r in s["suelo"]]
def libra(p, m=1.):
    """Que puntos (n, 2) quedan fuera de todas las explanadas: ahi no va ni arbol ni mobiliario."""
    p = np.atleast_2d(np.asarray(p, float)); ok = np.ones(len(p), bool)
    for x, y, g, l, a in suelos(): t = np.radians(g); v = p-(x, y); ok &= ~((abs(v@(np.cos(t), np.sin(t))) < l/2+m) & (abs(v@(-np.sin(t), np.cos(t))) < a/2+m))
    return ok
def main():
    import escena as e
    R = json.load(open("salida/replica/red_ciudad.json", encoding="utf-8")); G = {g["pieza"] for g in json.load(open("salida/replica/gasolineras.json"))}; Z = {z["t"]: np.array(z["centro"][:2]) for z in R["piezas"] if z["t"] not in G}; o = []
    for n, s in S.items():                                          # cada uno, de un cruce distinto: el juego solo admite una empresa o un garaje por pieza
        if not s["puntos"]: print(f"{n}: solo explanada"); continue
        c = np.mean([q[1:3] for q in s["puntos"]], 0); t = min(Z, key=lambda k: np.hypot(*(Z[k]-c))); lejos = float(np.hypot(*(Z.pop(t)-c))); h = [float(e.alt(np.array(q[1:3], float))) for q in s["puntos"]]
        for r in s["suelo"]:
            k = np.radians(r[2]); u, v = np.meshgrid(np.linspace(-.5, .5, 40)*r[3], np.linspace(-.5, .5, 30)*r[4]); q = np.stack([r[0]+u*np.cos(k)-v*np.sin(k), r[1]+u*np.sin(k)+v*np.cos(k)], -1).reshape(-1, 2); print(f"  {n}: explanada {r[3]:.0f} x {r[4]:.0f} m; con casa encima {np.mean([bool(e.hay(x)) for x in q]):.0%}; desnivel {np.ptp(e.alt(q)):.1f} m")
        for (tipo, x, y, g), z in zip(s["puntos"], h):
            if e.hay(np.array([x, y])): raise SystemExit(f"{n}: {tipo} cae dentro de una casa")
            a = np.radians(g); o.append(dict(servicio=n, empresa=s.get("empresa"), tipo=tipo, pieza=t, p=[x, y, round(z, 3)], d=[round(float(np.cos(a)), 5), round(float(np.sin(a)), 5)]))
        print(f"{n}: {t} a {lejos:.0f} m; altos {min(h):.1f} a {max(h):.1f}")
    json.dump(o, open("salida/replica/servicios.json", "w"), indent=0); print(len(o), "puntos")
if __name__ == "__main__": main()
