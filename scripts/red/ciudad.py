"""Lo que las afueras necesitan saber de la ciudad a tamano real: altura del suelo, borde, salidas y niveles del rio."""
import json, struct, sys
import numpy as np
from scipy.ndimage import map_coordinates
sys.path[:0] = ["scripts/datos"]
from tramos_geo import ALC, C1, CIU, rad, r1
BAJA = CIU["baja"]; _g = np.radians(CIU["giro"]); _C, _S = np.cos(_g), np.sin(_g)
_b = open("salida/replica/terreno.bin", "rb").read(); _, _ny, _nx = struct.unpack_from("<3i", _b); _x0, _y0 = struct.unpack_from("<2f", _b, 12); _Z = np.frombuffer(_b, "<f4", _ny*_nx, 20).reshape(_ny, _nx)
def alt(p):
    """Altitud real (m) de un punto del juego dentro de la ciudad."""
    p = np.asarray(p, float); X, Z = p[..., 0]-CIU["x"], p[..., 1]-CIU["z"]; return map_coordinates(_Z, [(_S*X-_C*Z-_y0)/4, (_C*X+_S*Z-_x0)/4], order=1, mode="nearest")
SALIDAS = {k: dict(v, y=v["alt"]-BAJA) for k, v in (json.load(open("data/salidas_ciudad.json", encoding="utf-8")) | json.load(open("data/salida_circuito.json", encoding="utf-8"))).items()}
_a = np.linspace(-np.pi, np.pi, 1441); _u = np.c_[np.cos(_a), np.sin(_a)]; BORDE = ALC+(r1(_u)-2)[:, None]*_u
def en_borde(p, v):
    """Valor en el borde de la ciudad en la direccion de cada punto."""
    d = np.asarray(p, float)-ALC; return np.interp(np.arctan2(d[..., 1], d[..., 0]), _a, v)
def niveles(G):
    """Altura del agua (m del juego) en cada punto del eje: escalones de poco mas de un metro, siempre hacia abajo. None fuera de la ciudad."""
    d = rad(G) < C1-5; k = np.flatnonzero(d); w = np.full(len(G), np.nan); L = np.minimum.accumulate(alt(G[k])); o = np.empty(len(k)); i = 0
    while i < len(k): j = i+int((L[i:] > L[i]-1.6).sum()); o[i:j] = L[i]; i = j
    w[k] = o+.12-BAJA; w[:k[0]] = w[k[0]]; w[k[-1]+1:] = w[k[-1]]
    for a, b in zip(k, k[1:]): w[a+1:b] = w[a]
    return w
