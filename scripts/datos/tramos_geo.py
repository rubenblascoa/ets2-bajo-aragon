"""Posicion en el juego: escala 1:19,9 y ensanche de Alcañiz. Definicion unica."""
import json, math
import numpy as np
J = json.load(open("data/escala_juego.json", encoding="utf-8")); K = math.cos(math.radians(41))
def juego(la, lo):
    x, z = lo*111.32*K, -la*111.2; return J["a"]*x - J["b"]*z + J["tx"], J["a"]*z + J["b"]*x + J["tz"]
ALC = np.array(juego(41.0510, -.1335)); R0, R1, RF = 1868/19.8648, 1868/2, 2400.
def plano(la, lo):
    """Escala del juego con el casco de Alcañiz (1868 m reales de radio) a 1:2. El ensanche se reparte fuera y acaba a 2400 m de juego."""
    p = np.array(juego(la, lo)); d = p-ALC; r = np.hypot(*d)
    if r >= RF or r == 0: return p
    n = r*R1/R0 if r < R0 else R1+(r-R0)*(RF-R1)/(RF-R0)
    return ALC+d*n/r
