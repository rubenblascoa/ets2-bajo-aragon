"""Choque de la ciudad: una caja por fachada, monumento o tronco, en el formato del juego (.pmc). -> salida/replica/choque/ch_XXYY.pmc y choque.json
El juego ignora el .pmc de un modelo suelto; el de una senal lo usa (probado). Por eso va en senales invisibles, una por cuadro de 64 m (CiudadReal.cs).
Estructura: ConverterPIX (structs/pmc.h), comprobada con los del juego (`ba11 pmc`). Las cajas llevan centro, giro (w, x, y, z) y medidas enteras.
Uso: python scripts/replica/choque.py   (despues de fabrica.py, suelo_real.py, arboles.py y red_ciudad.py). Las cajas que pisan un carril se quitan; sale con 1 si son mas del 1,5 %."""
import json, os, struct, sys
import numpy as np
sys.path[:0] = ["scripts/datos"]; from tramos_geo import rad_l
from scipy.spatial import cKDTree
DEFAULT = 0x1573c3e700                                               # token de "default", leido en los archivos del juego
def caja(k, c, dx, dy, l, h, g):
    """c: centro (x este, y norte, z alto) respecto al origen del modelo; (dx, dy): rumbo del largo l; h alto y g grueso."""
    a = np.arctan2(dy, dx)/2; n = 0
    for x in reversed(str(k+1)): n = n*38+int(x)+1
    return struct.pack("<iiIfQ3f4f3f", 1, 64, 6, 1., n, c[0], c[2], -c[1], np.cos(a), 0., np.sin(a), 0., l, h, g)
def pmc(C):
    b = b"".join(caja(k, *c) for k, c in enumerate(C)); return struct.pack("<10I", 6, 1, 1, 7, 0, 40, 48, 56, 84, 84)+struct.pack("<QQ", DEFAULT, DEFAULT)+bytes(28)+struct.pack("<I", 88)+b+struct.pack("<ii", 6, -1)
def carriles():
    q, h = [], []
    for z in json.load(open("salida/replica/red_ciudad.json", encoding="utf-8"))["piezas"]:
        for c in z["curvas"]:                                        # y las curvas de los cruces, como las traza el juego
            t = np.linspace(0, 1, max(3, int(c["L"])))[:, None]; a, b, da, db = (np.array(c[k])[:2] for k in ("p", "q", "dp", "dq")); X = (2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*c["L"]*da+(-2*t**3+3*t**2)*b+(t**3-t**2)*c["L"]*db; q.append(X); h.append(c["p"][2]+(c["q"][2]-c["p"][2])*t[:, 0])
    for v in json.load(open("salida/replica/red_ciudad.json", encoding="utf-8"))["vias"]:
        p = np.array(v["p"]); g = np.gradient(p[:, :2], axis=0); g /= np.hypot(*g.T)[:, None]+1e-9; n = np.column_stack([g[:, 1], -g[:, 0]])
        for s in ((1, -1) if not v["un"] else (0,)):
            r = p[:, :2]+n*v["o"]*s
            for i in range(len(r)-1): k = max(2, int(np.hypot(*(r[i+1]-r[i])))+1); t = np.linspace(0, 1, k)[:, None]; q.append(r[i]+(r[i+1]-r[i])*t); h.append(p[i, 2]+(p[i+1, 2]-p[i, 2])*t[:, 0])
    return np.vstack(q), np.concatenate(h)
def main():
    L = [c for l in json.load(open("salida/replica/cajas.json")).values() for c in l]; Z = np.load("salida/replica/alturas.npy"); X0 = np.array([-1400., -1400.])
    for a in json.load(open("salida/replica/arboles.json"))["arboles"]: j = np.round((np.array(a[:2])-X0)/4).astype(int); L.append([a[0], a[1], float(Z[j[1], j[0]])+2, 1., 0., .5, 6., .5])
    q, h = carriles(); K = cKDTree(q); G, mal, n = {}, [], 0
    for x, y, z, dx, dy, l, al, g in L:
        if rad_l((x, y)) > 1290: continue
        k = np.array(K.query_ball_point([x, y], l/2+1.5), int)
        if len(k):
            u = (q[k]-(x, y))@np.array([dx, dy]); v = abs((q[k]-(x, y))@np.array([-dy, dx]))
            if ((abs(u) < l/2+.3) & (v < g/2+.55) & (h[k] < z+al/2) & (h[k]+3 > z-al/2)).any(): mal.append((round(x, 1), round(y, 1))); continue      # esquina metida en un callejon: sin choque, para que nadie se quede atascado
        G.setdefault((int((x+2688)//64), int((y+1408)//64)), []).append((x, y, z, dx, dy, l, al, g)); n += 1
    os.makedirs("salida/replica/choque", exist_ok=True); [os.remove(f"salida/replica/choque/{f}") for f in os.listdir("salida/replica/choque")]; S = []
    for (i, j), C in sorted(G.items()):
        t = f"ch_{i:02d}{j:02d}"; o = i*64-2656, j*64-1376, float(np.median([c[2] for c in C])); S.append(dict(t=t, x=o[0], y=o[1], z=o[2], r=round(max(np.hypot(c[0]-o[0], c[1]-o[1])+c[5]/2 for c in C), 1)))
        open(f"salida/replica/choque/{t}.pmc", "wb").write(pmc([((x-o[0], y-o[1], z-o[2]), dx, dy, l, al, g) for x, y, z, dx, dy, l, al, g in C]))
    json.dump(S, open("salida/replica/choque.json", "w")); print(f"{len(S)} cuadros de 64 m con {n} cajas de choque (el que mas, {max(map(len, G.values()))}); quitadas por pisar un carril: {len(mal)}", mal[:8]); return len(mal) > .015*n
if __name__ == "__main__": sys.exit(bool(main()))
