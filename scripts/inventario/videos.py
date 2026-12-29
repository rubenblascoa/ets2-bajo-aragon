"""Señales vistas en vídeos de YouTube -> data/inventario_videos.csv, que inventario.py añade al inventario.
Uso: python scripts/inventario/videos.py   (y después inventario.py)
Se vieron en el navegador, sin descargar nada. Cada fila de data/videos/observaciones.csv dice en qué segundo se vio.
El sitio sale de interpolar entre dos puntos conocidos del mismo recorrido (data/videos/puntos.csv): hitos, rotondas, viaductos.
Solo queda verificada si la confirma un vídeo de otro autor. El error en el sitio lo mide 'error()'."""
import csv, sys
import numpy as np
sys.path[:0] = ["scripts/datos", "scripts/inventario"]
from geo import utm
from tierra import inversa
VIA = {"A1": ("N-232", 1), "A2": ("N-211", -1), "B1": ("N-232", -1), "B2": ("N-211", 1), "C1": ("N-232", 1), "D1": ("N-211", 1), "X1": ("N-211", 1), "G1": ("N-232", -1), "R1": ("N-211", -1), "R2": ("N-232", -1)}
A = {"límite de velocidad", "prohibición", "peligro", "curva peligrosa", "orientación", "panel de curva", "carriles", "aviso de radar"}
def lee(p, d=","): return list(csv.DictReader(open(p, encoding="utf-8"), delimiter=d))
def ajuste(EJE):
    """Por tramo: segundos y distancia sobre el eje de la carretera."""
    T = {}
    for q in lee("data/videos/puntos.csv"):
        e = EJE[VIA[q["tramo"]][0]]
        if q["lat"]: s = e.proy(np.array(utm(float(q["lat"]), float(q["lon"]))))[0]
        else: k = float(q["que"].split()[1]); g = np.linspace(0, e.s[-1], 20001); s = float(g[np.abs(np.array([e.pk(x) for x in g])-k).argmin()])
        T.setdefault(q["tramo"], []).append((float(q["t"]), s, q["que"]))
    for k in T:
        T[k].sort(); d = np.diff([s for _, s, _ in T[k]])*VIA[k][1]
        if (d <= 0).any(): raise SystemExit(f"{k}: los puntos no avanzan: {T[k]}")
    return T
def sitio(P, t):
    """Interpola; fuera de los puntos sigue con la velocidad del tramo más cercano."""
    x, y = [p[0] for p in P], [p[1] for p in P]
    if t < x[0]: return y[0]+(t-x[0])*(y[1]-y[0])/(x[1]-x[0])
    if t > x[-1]: return y[-1]+(t-x[-1])*(y[-1]-y[-2])/(x[-1]-x[-2])
    return float(np.interp(t, x, y))
def error(T): return [(k, P[i][2], abs(sitio(P[:i]+P[i+1:], P[i][0])-P[i][1])) for k, P in T.items() for i in range(1, len(P)-1)]
def filas(EJE, dentro, TERMINO, CAMPOS):
    T = ajuste(EJE); V = {v["video"]: v for v in lee("data/videos/videos.csv")}; R = []
    for o in lee("data/videos/observaciones.csv", ";"):
        r, sg = VIA[o["tramo"]]; e = EJE[r]; s = sitio(T[o["tramo"]], float(o["t"])); p = np.array([np.interp(s, e.s, e.p[:, j]) for j in (0, 1)])
        if not dentro(TERMINO, p): continue
        la, lo = inversa(*p); v = V[o["tramo"][0]]; n = [o["nota"]] if o["nota"] else []
        if o["confirma"]: n.append("confirmada en "+V[o["confirma"][0]]["youtube"]+" s "+o["confirma"].split()[1])
        R.append(dict(zip(CAMPOS, [f"yt:{o['tramo']}-{o['t']}", o["tipo"], o["codigo"], o["texto"], r, f"{e.pk(s):.3f}", "creciente" if sg > 0 else "decreciente", "derecha" if sg > 0 else "izquierda", round(la, 6), round(lo, 6), "en servicio", f"YouTube {v['youtube']} s {o['t']}", v["publicado"], "A" if o["tipo"] in A else "B", "sí" if o["confirma"] else "no", "; ".join(n+["sitio aproximado"])])))
    return R, T
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    from inventario import CAMPOS, EJE, TERMINO, dentro
    R, T = filas(EJE, dentro, TERMINO, CAMPOS)
    with open("data/inventario_videos.csv", "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, CAMPOS); w.writeheader(); w.writerows(R)
    E = error(T); print(len(R), "señales dentro del término;", sum(r["verificado"] == "sí" for r in R), "confirmadas por otro autor"); [print(k, q, round(x), "m") for k, q, x in E]; print("error mediano", round(np.median([x for *_, x in E])), "m")
    for k, P in T.items(): print(k, "m/s", [round(abs((b[1]-a[1])/(b[0]-a[0]))) for a, b in zip(P, P[1:])])
