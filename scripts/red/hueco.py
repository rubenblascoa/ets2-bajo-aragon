"""Lo que las afueras necesitan saber de MotorLand (scripts/circuito): altura del suelo, metros hasta su borde y ejes. En puntos del juego."""
import json, sys
import numpy as np
from scipy.ndimage import map_coordinates
sys.path[:0] = ["scripts/datos"]
from tramos_geo import CIU
_g = np.radians(CIU["giro"]); _C, _S = np.cos(_g), np.sin(_g); _J = json.load(open("salida/circuito/cuadro.json")); _Z, _D = np.load("salida/circuito/alturas.npy"), np.load("salida/circuito/distancia.npy")
def _ij(p): p = np.asarray(p, float); X, Z = p[..., 0]-CIU["x"], p[..., 1]-CIU["z"]; return np.stack([_S*X-_C*Z-_J["y0"], _C*X+_S*Z-_J["x0"]])/4
def alt(p):
    if np.ndim(p) == 1: return alt(np.asarray(p)[None])[0]
    return map_coordinates(_Z, _ij(p), order=1, mode="nearest")
def lejos(p):
    """Metros hasta el borde del recinto: negativo dentro. Fuera del recuadro se suma lo que falta hasta el."""
    if np.ndim(p) == 1: return lejos(np.asarray(p)[None])[0]
    i = _ij(p); m = np.array(_D.shape).reshape(2, *[1]*(i.ndim-1))-1; c = np.clip(i, 0, m); return map_coordinates(_D, c, order=1)+np.hypot(*(i-c))*4-_J["recinto"]
_A, _F = np.load("salida/circuito/amplio.npy"), None
def real(p):
    """Altura real de los alrededores y cuanto manda (1 junto al recinto, 0 donde ya manda el relieve a la escala del juego): hasta 900 m, menos cerca de nuestras carreteras."""
    global _F
    from scipy.spatial import cKDTree
    if _F is None: _F = cKDTree(np.vstack([np.array(e["eje"])[:, :2] for e in json.load(open("data/red.json", encoding="utf-8"))["enlaces"] if not {"s_motorland", "s_estanca"} & {e["de"], e["a"]}]))
    p = np.asarray(p, float); l = lejos(p); i = _ij(p); q = np.stack([(i[0]*4+_J["y0"]-_J["ay"])/10, (i[1]*4+_J["x0"]-_J["ax"])/10]); u = np.clip((l-10)/40, 0, 1); h = alt(p)*(1-u)+map_coordinates(_A, q, order=1, mode="nearest")*u
    R = np.clip(_F.query(p)[0]*.7, 230, 900); t = np.clip((l-36)/R, 0, 1); return h, 1-t*t*(3-2*t)
EJES = np.array([[_C*q[0]+_S*q[1]+CIU["x"], _S*q[0]-_C*q[1]+CIU["z"]] for v in json.load(open("salida/circuito/red_ciudad.json", encoding="utf-8"))["vias"] for q in v["p"]])
