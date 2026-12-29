"""Puentes de la ciudad: el modelo del IGN trae el suelo de abajo, asi que la calle iria hasta el rio. Aqui, el tablero: recto de estribo a estribo.
Tramos con bridge en OpenStreetMap, de calles para coches y de mas de 25 m."""
import json, numpy as np
import escena as e
COCHES = ("trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "trunk_link", "secondary_link", "tertiary_link")
def _todos():
    O = {}
    for w in e.J("data/osm/alcaniz_vias.json"):
        t = w["tags"]
        if not t.get("bridge") or t.get("highway") not in COCHES or "geometry" not in w: continue
        q = np.array([e.ll(g["lat"], g["lon"]) for g in w["geometry"]])
        if np.hypot(*np.diff(q, axis=0).T).sum() > 25 and np.hypot(*q.T).min() < 1290: O[w["id"]] = q
    return O
PUENTES = _todos()
def en_via(q):
    """Tramos de la linea q que van por un puente: [(desde, hasta, altura si acaba fuera de la ciudad)]. Una calle que pasa por debajo no toca los dos estribos."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; o = []
    def donde(p):
        a, b = q[:-1], q[1:]; v = b-a; t = np.clip(((p-a)*v).sum(1)/np.maximum((v*v).sum(1), 1e-9), 0, 1); d = np.hypot(*(a+v*t[:, None]-p).T); k = int(d.argmin()); return s[k]+t[k]*(s[k+1]-s[k]), d[k]
    for b in PUENTES.values():
        r = np.hypot(*b.T)
        if r.max() > 1300:                                           # el puente cruza el borde: en el borde, la altura que le toca al tablero
            if r[0] > r[-1]: b = b[::-1]
            t = np.r_[0, np.cumsum(np.hypot(*np.diff(b, axis=0).T))]; f = np.linspace(0, t[-1], 400); p = np.c_[np.interp(f, t, b[:, 0]), np.interp(f, t, b[:, 1])]; k = int((np.hypot(*p.T) < 1300).sum())-1
            z = e.alt(b[[0, -1]]); A = [donde(p[0]), donde(p[k//2]), donde(p[k])]
            if max(d for _, d in A) > 9: continue
            y = float(z[0]+(z[1]-z[0])*f[k]/t[-1]); o.append((0., A[0][0], y) if A[2][0] < A[0][0] else (A[0][0], float(s[-1]), y)); continue
        A = [donde(p) for p in (b[0], b[len(b)//2] if len(b) > 2 else b.mean(0), b[-1])]
        if max(d for _, d in A) > 9 or max(d for _, d in A[1:2]) > 4 or abs(A[2][0]-A[0][0]) < 20: continue
        x, y = sorted((A[0][0], A[2][0])); o.append((x if x > 4 else 0., y if y < s[-1]-4 else float(s[-1]), None))
    return sorted(o)
