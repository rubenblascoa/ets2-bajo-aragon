"""Posicion en el juego: escala 1:19,9 fuera y Alcañiz a tamano real (decision 027). Definicion unica.
Hasta C1 = 1300 m del centro, 1:1; de ahi a RF = 2400 m, las afueras van cambiando de escala; mas lejos, 1:19,9 exacta."""
import json, math
import numpy as np
J = json.load(open("data/escala_juego.json", encoding="utf-8")); K = math.cos(math.radians(41)); ESC = 1000/math.hypot(J["a"], J["b"])
def juego(la, lo):
    x, z = lo*111.32*K, -la*111.2; return J["a"]*x - J["b"]*z + J["tx"], J["a"]*z + J["b"]*x + J["tz"]
VIEJO = np.array(juego(41.0510, -.1335)); C1, RF, POT = 1300., 2400., .55; C0 = C1/19.8648
CIU = json.load(open("data/ciudad_1a1.json", encoding="utf-8")); ALC = np.array([CIU["x"], CIU["z"]])       # Plaza de España: centro del reparto y origen de la ciudad
def estira(r):
    """Distancia al centro a la escala del juego -> distancia en el mapa."""
    r = np.asarray(r, float); return np.where(r >= RF, r, np.where(r < C0, r*C1/C0, C1+(RF-C1)*(np.clip((r-C0)/(RF-C0), 0, 1))**POT))
def encoge(n):
    """Al reves que estira."""
    n = np.asarray(n, float); return np.where(n >= RF, n, np.where(n < C1, n*C0/C1, C0+(RF-C0)*(np.clip((n-C1)/(RF-C1), 0, 1))**(1/POT)))
def plano(la, lo):
    p = np.array(juego(la, lo)); d = p-ALC; r = np.hypot(*d); return p if r == 0 else ALC+d*float(estira(r))/r
def de_v02(p):
    """Punto elegido a mano sobre el mapa de la v0.2 (casco a 1:2) -> el mismo sitio en el reparto actual."""
    A0, A1 = 1868/19.8648, 934.; d = np.array(p, float)-VIEJO; n = np.hypot(*d)
    if n < RF and n > 0: d = d/n*(n*A0/A1 if n < A1 else A0+(n-A1)*(RF-A0)/(RF-A1))
    q = VIEJO+d-ALC; n = np.hypot(*q); return ALC+q/max(n, 1e-9)*float(estira(n))
