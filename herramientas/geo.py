"""Coordenadas del proyecto. ETRS89 / UTM 30N (EPSG:25830) <-> juego, a 1:1.

x crece al este, z crece al sur, y es la altitud real en metros.
El centro de Alcaniz se ancla en ORIGEN_JUEGO. Es la unica definicion: no repetir en otros scripts.
"""
import math

A, F = 6378137.0, 1 / 298.257222101  # elipsoide GRS80
K0, LON0, FE = 0.9996, math.radians(-3), 500000.0
E2 = F * (2 - F)
EP2 = E2 / (1 - E2)

ALCANIZ = (41.0510, -0.1335)          # lat, lon
ORIGEN_JUEGO = (-132000.0, 36000.0)   # x, z: Atlantico, al oeste de Iberia (docs/viabilidad.md)

def utm(lat, lon):
    p, l = math.radians(lat), math.radians(lon)
    s, c, t = math.sin(p), math.cos(p), math.tan(p) ** 2
    n = A / math.sqrt(1 - E2 * s * s)
    cc, a = EP2 * c * c, (l - LON0) * c
    m = A * ((1 - E2/4 - 3*E2**2/64 - 5*E2**3/256) * p - (3*E2/8 + 3*E2**2/32 + 45*E2**3/1024) * math.sin(2*p)
             + (15*E2**2/256 + 45*E2**3/1024) * math.sin(4*p) - 35*E2**3/3072 * math.sin(6*p))
    e = FE + K0 * n * (a + (1 - t + cc) * a**3/6 + (5 - 18*t + t*t + 72*cc - 58*EP2) * a**5/120)
    nn = K0 * (m + n * math.tan(p) * (a*a/2 + (5 - t + 9*cc + 4*cc*cc) * a**4/24
               + (61 - 58*t + t*t + 600*cc - 330*EP2) * a**6/720))
    return e, nn

E0, N0 = utm(*ALCANIZ)

def juego(lat, lon):
    e, n = utm(lat, lon)
    return ORIGEN_JUEGO[0] + e - E0, ORIGEN_JUEGO[1] - (n - N0)

def a_utm(x, z):
    return E0 + x - ORIGEN_JUEGO[0], N0 - (z - ORIGEN_JUEGO[1])

def geodesica(p, q):
    """Distancia real sobre el elipsoide (Vincenty), para medir el error de escala."""
    b = A * (1 - F); U1 = math.atan((1-F)*math.tan(math.radians(p[0]))); U2 = math.atan((1-F)*math.tan(math.radians(q[0])))
    L = math.radians(q[1]-p[1]); lam = L
    if p == q: return 0.0
    for _ in range(50):
        ss = math.hypot(math.cos(U2)*math.sin(lam), math.cos(U1)*math.sin(U2)-math.sin(U1)*math.cos(U2)*math.cos(lam))
        cs = math.sin(U1)*math.sin(U2)+math.cos(U1)*math.cos(U2)*math.cos(lam); sg = math.atan2(ss, cs)
        sa = math.cos(U1)*math.cos(U2)*math.sin(lam)/ss; c2 = 1-sa*sa
        cm = cs-2*math.sin(U1)*math.sin(U2)/c2 if c2 else 0
        C = F/16*c2*(4+F*(4-3*c2)); prev = lam
        lam = L+(1-C)*F*sa*(sg+C*ss*(cm+C*cs*(2*cm*cm-1)))
        if abs(lam-prev) < 1e-13: break
    u2 = c2*(A*A-b*b)/(b*b); AA = 1+u2/16384*(4096+u2*(-768+u2*(320-175*u2))); B = u2/1024*(256+u2*(-128+u2*(74-47*u2)))
    return b*AA*(sg-B*ss*(cm+B/4*(cs*(2*cm*cm-1)-B/6*cm*(4*ss*ss-3)*(4*cm*cm-3))))
