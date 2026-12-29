"""Edificios reales a los lados de un tramo de la red: orden, lado, fachada, fondo, plantas, uso y retranqueo (Catastro INSPIRE).
Uso: python scripts/tramo/fachadas.py   -> data/fachadas_tramo.json"""
import json, re, sys, zipfile
import numpy as np
sys.path[:0] = ["scripts/red", "scripts/datos"]; sys.stdout.reconfigure(encoding="utf-8")
from relieve import a_real
TRAMO = [("poligono_norte", "gasolinera"), ("gasolinera", "avda_zaragoza"), ("avda_zaragoza", "n232a_n211a")]

E = json.load(open("salida/relieve.json", encoding="utf-8"))["enlaces"]
J = np.vstack([np.array(next(e for e in E if (e["de"], e["a"]) == t)["nodos"])[:, [0, 2]] for t in TRAMO])
s = np.r_[0, np.cumsum(np.hypot(*np.diff(J, axis=0).T))]; q = np.arange(0, s[-1], 4.); J = np.c_[np.interp(q, s, J[:, 0]), np.interp(q, s, J[:, 1])]
R = a_real(J)[0]; D = np.gradient(R, axis=0); D /= np.hypot(*D.T)[:, None]; largo = np.hypot(*np.diff(R, axis=0).T).sum()
print(f"tramo: {q[-1]:.0f} m de juego, {largo:.0f} m reales, 1:{largo/q[-1]:.2f}")

z = zipfile.ZipFile("data/grande/catastro/44013.zip"); lee = lambda f: z.read(next(n for n in z.namelist() if n.endswith(f))).decode("utf-8")
def trozos(t, etiqueta): return re.findall(rf"<bu-ext2d:{etiqueta} .*?</bu-ext2d:{etiqueta}>", t, re.S)
def aro(t): p = np.array(list(map(float, re.search(r"<gml:posList[^>]*>([^<]+)", t)[1].split()))).reshape(-1, 2); return p
G = {}
for t in trozos(lee("buildingpart.gml"), "BuildingPart"):
    ref = re.search(r"<base:localId>(\w+)_part", t)[1]; n = int((re.search(r"numberOfFloorsAboveGround>(\d+)", t) or [0, 0])[1]); p = aro(t)
    if np.hypot(*(R-p.mean(0)).T).min() < 70: G.setdefault(ref, []).append((n, p))
uso = {re.search(r"<base:localId>(\w+)<", t)[1]: ((re.search(r"currentUse>([^<]+)", t) or [0, "?"])[1], (re.search(r"<bu-core2d:beginning>(\d{4})", t) or [0, "?"])[1]) for t in trozos(lee("building.gml"), "Building")}
S = []
for ref, L in G.items():
    p = np.vstack([a for _, a in L]); c = p.mean(0); i = int(np.hypot(*(R-c).T).argmin()); d = D[i]; n = np.array([d[1], -d[0]])          # derecha segun se entra a Alcañiz
    l, f = (p-R[i])@d, (p-R[i])@n; lado = "der" if f.mean() > 0 else "izq"; f = f if lado == "der" else -f
    A = lambda a: abs(np.dot(a[:, 0], np.roll(a[:, 1], 1))-np.dot(a[:, 1], np.roll(a[:, 0], 1)))/2
    ar = sum(A(a) for _, a in L); al = max((n_ for n_, a in L if A(a) > .15*ar), default=max(n_ for n_, _ in L))
    if ar < 40 or al == 0: continue
    S.append(dict(ref=ref, s=round(float(q[i]), 1), lado=lado, fachada=round(float(np.ptp(l)), 1), fondo=round(float(np.ptp(f)), 1), retranqueo=round(float(f.min()), 1), plantas=al, uso=uso.get(ref, ("?", "?"))[0].split("_", 1)[-1], anyo=uso.get(ref, ("?", "?"))[1], area=round(float(ar))))
S.sort(key=lambda b: (b["lado"], b["s"])); json.dump(S, open("data/fachadas_tramo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
for b in S:
    if b["retranqueo"] < 32: print(f"{b['lado']} {b['s']:6.0f}  fachada {b['fachada']:5} fondo {b['fondo']:5} a {b['retranqueo']:5} m  {b['plantas']} pl  {b['uso']:16} {b['anyo']} {b['ref']}")
