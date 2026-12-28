"""Prueba C: 2 km reales de la A-1409 a 1:1. Lee OSM y MDT del IGN, escribe datos/prueba_c.json y mide el error."""
import json, math, sys
import numpy as np, tifffile
import geo
sys.stdout.reconfigure(encoding="utf-8")

W = json.load(open("referencias/osm/carreteras.json", encoding="utf-8"))["elements"]
via = next(w for w in W if w["id"] == 50235794)
ll = [(p["lat"], p["lon"]) for p in via["geometry"]][::-1]          # de Alcaniz hacia el sur
real = sum(geo.geodesica(a, b) for a, b in zip(ll, ll[1:]))
osm = np.array([geo.juego(*p) for p in ll])

# --- Relieve: MDT 5 m del IGN (CC BY 4.0 scne.es)
with tifffile.TiffFile("datos/ign/mdt5_a1409.tif") as t:
    mdt = t.asarray().astype(float); tg = t.pages[0].tags
    dx, dy, _ = tg["ModelPixelScaleTag"].value; tie = tg["ModelTiepointTag"].value
def altitud(x, z):
    e, n = geo.a_utm(x, z)
    c, f = (e - tie[3]) / dx - .5, (tie[4] - n) / dy - .5
    i, j = int(math.floor(f)), int(math.floor(c)); a, b = f - i, c - j
    q = mdt[i:i+2, j:j+2]
    return float((q[0,0]*(1-b)+q[0,1]*b)*(1-a) + (q[1,0]*(1-b)+q[1,1]*b)*a)

def a_lo_largo(pts):
    return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
s = a_lo_largo(osm)

# --- Nodos: vertices de OSM, sin tramos de menos de 12 m
idx = [0]
for i in range(1, len(osm) - 1):
    if s[i] - s[idx[-1]] >= 12 and s[-1] - s[i] >= 12: idx.append(i)
idx.append(len(osm) - 1)
xz, sn = osm[idx], s[idx]

# --- Rasante: altitud cada 5 m, suavizada con ventana gaussiana de 25 m
ss = np.arange(0, s[-1], 5.0)
bruto = np.array([altitud(np.interp(v, s, osm[:,0]), np.interp(v, s, osm[:,1])) for v in ss])
def suave(v):
    w = np.exp(-.5*((ss - v)/25)**2); return float((w*bruto).sum()/w.sum())
y = np.array([suave(v) for v in sn])
nodos = [[float(a), float(h), float(b)] for (a, b), h in zip(xz, y)]

# --- Medicion: curva del juego (Hermite con tangente = cuerda) contra el eje de OSM
tan = np.zeros_like(xz); d = np.diff(xz, axis=0); u = d/np.hypot(*d.T)[:,None]
tan[0], tan[-1] = u[0], u[-1]; m = u[:-1] + u[1:]; tan[1:-1] = m/np.hypot(*m.T)[:,None]
curva = []
for i in range(len(xz)-1):
    L = np.hypot(*(xz[i+1]-xz[i]))
    for t in np.linspace(0, 1, 12, endpoint=False):
        curva.append((2*t**3-3*t*t+1)*xz[i] + (t**3-2*t*t+t)*L*tan[i] + (3*t*t-2*t**3)*xz[i+1] + (t**3-t*t)*L*tan[i+1])
curva = np.array(curva + [xz[-1]])
def dist_a_linea(p):
    a, b = osm[:-1], osm[1:]; ab = b-a
    t = np.clip(((p-a)*ab).sum(1)/(ab*ab).sum(1), 0, 1); return np.hypot(*(a+ab*t[:,None]-p).T).min()
err = np.array([dist_a_linea(p) for p in curva]); largo = a_lo_largo(curva)[-1]
pend = np.abs(np.diff(y)/np.diff(sn))*100
inf = dict(longitud_real_m=round(real, 1), longitud_juego_m=round(float(largo), 1), error_longitud_pct=round(100*(largo-real)/real, 3),
           desvio_max_m=round(float(err.max()), 2), desvio_medio_m=round(float(err.mean()), 2), nodos=len(nodos),
           altitud_min=round(float(y.min()), 1), altitud_max=round(float(y.max()), 1), pendiente_max_pct=round(float(pend.max()), 1),
           ajuste_rasante_max_m=round(float(np.abs(np.array([suave(v) for v in ss])-bruto).max()), 2))
json.dump(dict(nodos=nodos, informe=inf), open("datos/prueba_c.json", "w"), indent=1)
print(json.dumps(inf, indent=1, ensure_ascii=False)); print("norte", nodos[0], "sur", nodos[-1])
