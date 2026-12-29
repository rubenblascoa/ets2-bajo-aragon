"""UTM 30N -> latitud y longitud, por aproximaciones sucesivas sobre geo.utm."""
import sys; sys.path.insert(0, "scripts/datos")
from geo import utm
def inversa(e, n):
    la, lo = 41.05, -.1335
    for _ in range(12):
        x, y = utm(la, lo); a = utm(la+1e-5, lo); b = utm(la, lo+1e-5)
        J = ((a[0]-x)/1e-5, (b[0]-x)/1e-5, (a[1]-y)/1e-5, (b[1]-y)/1e-5); d = J[0]*J[3]-J[1]*J[2]; dx, dy = e-x, n-y
        la += (J[3]*dx-J[1]*dy)/d; lo += (J[0]*dy-J[2]*dx)/d
    return la, lo
