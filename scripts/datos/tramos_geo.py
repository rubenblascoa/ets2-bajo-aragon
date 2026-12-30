"""Posicion en el juego: escala 1:19,9 fuera y Alcañiz a tamano real (decision 027). Definicion unica.
Hasta C1 = 1300 m del centro, 1:1; de ahi a RF = 2400 m, las afueras van cambiando de escala; mas lejos, 1:19,9 exacta."""
import json, math
import numpy as np
J = json.load(open("data/escala_juego.json", encoding="utf-8")); K = math.cos(math.radians(41)); ESC = 1000/math.hypot(J["a"], J["b"])
def juego(la, lo):
    x, z = lo*111.32*K, -la*111.2; return J["a"]*x - J["b"]*z + J["tx"], J["a"]*z + J["b"]*x + J["tz"]
VIEJO = np.array(juego(41.0510, -.1335)); C1, RF, POT = 1300., 2400., .55; C0 = C1/19.8648
CIU = json.load(open("data/ciudad_1a1.json", encoding="utf-8")); ALC = np.array([CIU["x"], CIU["z"]])       # Plaza de España: centro del reparto y origen de la ciudad
# El borde de la ciudad: un circulo de 1.300 m que se alarga al oeste por la avenida Zaragoza (decision 030). Grados al norte del oeste -> radio. Por el sur sigue a la nacional
LIMITE = np.array(CIU["limite"], float); _g = math.radians(CIU["giro"])
def _r1(x, y): return np.interp(np.degrees(np.arctan2(y, -x)), LIMITE[:, 0], LIMITE[:, 1])
def rad_l(p):
    """Distancia al centro de un punto en metros reales, descontado lo que se alarga el borde: < C1, dentro de la ciudad."""
    p = np.asarray(p, float); x, y = p[..., 0], p[..., 1]; return np.hypot(x, y)-_r1(x, y)+C1
def r1(d): d = np.asarray(d, float); X, Z = d[..., 0], d[..., 1]; return _r1(math.cos(_g)*X+math.sin(_g)*Z, math.sin(_g)*X-math.cos(_g)*Z)      # radio del borde en la direccion d del juego
def rad(p): d = np.asarray(p, float)-ALC; return np.hypot(d[..., 0], d[..., 1])-r1(d)+C1
def _hasta(c1): return np.minimum(RF+(c1-C1), 3050.)                # donde vuelve la escala del juego; al oeste no puede pasar del limite de sectores
def estira(r, c1=C1):
    """Distancia al centro a la escala del juego -> distancia en el mapa."""
    r = np.asarray(r, float); f = _hasta(c1); return np.where(r >= f, r, np.where(r < c1/19.8648, r*19.8648, c1+(f-c1)*(np.clip((r-c1/19.8648)/(f-c1/19.8648), 0, 1))**POT))
def encoge(n, c1=C1):
    """Al reves que estira."""
    n = np.asarray(n, float); f = _hasta(c1); return np.where(n >= f, n, np.where(n < c1, n/19.8648, c1/19.8648+(f-c1/19.8648)*(np.clip((n-c1)/(f-c1), 0, 1))**(1/POT)))
def plano(la, lo):
    p = np.array(juego(la, lo)); d = p-ALC; r = np.hypot(*d); return p if r == 0 else ALC+d*float(estira(r, r1(d)))/r
def de_v02(p):
    """Punto elegido a mano sobre el mapa de la v0.2 (casco a 1:2) -> el mismo sitio en el reparto actual."""
    A0, A1 = 1868/19.8648, 934.; d = np.array(p, float)-VIEJO; n = np.hypot(*d)
    if n < RF and n > 0: d = d/n*(n*A0/A1 if n < A1 else A0+(n-A1)*(RF-A0)/(RF-A1))
    q = VIEJO+d-ALC; n = np.hypot(*q); return ALC+q/max(n, 1e-9)*float(estira(n, r1(q)))
