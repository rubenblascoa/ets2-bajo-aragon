"""Comercios de Alcañiz en su fachada, con su nombre real (decision 032). Sitio: OpenStreetMap (ODbL). Rotulos hechos desde cero: letra libre (DejaVu), sin logos.
data/tiendas_alcaniz.csv: metros desde la Plaza de España; alto del rotulo en metros (0: solo para gasolineras)."""
import csv, os, numpy as np
import escena as e
T = list(csv.DictReader(open("data/tiendas_alcaniz.csv", encoding="utf-8"), delimiter=";")); COL, FIL = 4, 32; assert len(T) <= COL*FIL
def uv(i):
    """Sitio del rotulo i en la lamina: cuatro columnas de 512 x 64."""
    c, f = i % COL, i//COL; return (c+.004)/COL, (c+.996)/COL, (f+.03)/FIL, (f+.97)/FIL
def uv4(i): a, b, c, d = uv(i); return [(a, d), (b, d), (b, c), (a, c)]
def cual(n): return next(i for i, t in enumerate(T) if t["rotulo"] == n)
def lamina():
    from PIL import Image, ImageDraw, ImageFont; import matplotlib
    im = Image.new("RGB", (2048, 2048), "#888888"); d = ImageDraw.Draw(im); L = os.path.join(matplotlib.get_data_path(), "fonts/ttf/")
    for i, t in enumerate(T):
        x, y = i % COL*512, i//COL*64; d.rectangle((x, y, x+511, y+63), fill="#"+t["fondo"]); f = L+("DejaVuSerif-Bold.ttf" if t["estilo"] == "s" else "DejaVuSans-Bold.ttf")
        k = next(k for k in range(50, 10, -1) if ImageFont.truetype(f, k).getlength(t["rotulo"]) < 480); d.text((x+256, y+31), t["rotulo"], font=ImageFont.truetype(f, k), fill="#"+t["letra"], anchor="mm")
        if t["estilo"] == "s": d.rectangle((x+3, y+3, x+508, y+60), outline="#"+t["letra"], width=2)
    return np.array(im)
clave = lambda P, Q: tuple(np.round([*P, *Q], 2))
def _paredes():
    """Cada comercio, a la pared mas cercana que da a la calle y en la que cabe el rotulo."""
    A, R = [], []
    for r, _, n, q in e.B:
        p = q[0]
        if np.hypot(*(p.mean(0)).T) > 3000: continue
        for a, b in zip(p, np.roll(p, -1, 0)):
            if np.hypot(*(b-a)) > 2.4: A.append((*a, *b)); R.append((r, n))
    A = np.array(A); P, D = A[:, :2], A[:, 2:]-A[:, :2]; l = np.hypot(*D.T); d = D/l[:, None]; f = np.c_[d[:, 1], -d[:, 0]]; M = P+D/2; V = np.vstack([v["q"] for v in e.VIAS if v["hw"] not in ("track", "service")]); from scipy.spatial import cKDTree
    dv = cKDTree(V).query(M+f*3)[0]; O = {}; malos = []
    for i, t in enumerate(T):
        if float(t["alto"]) == 0: continue
        x = np.array([float(t["este"]), float(t["norte"])]); u = np.clip(((x-P)*d).sum(1), 0, l); s = np.hypot(*(P+d*u[:, None]-x).T); an = float(t["alto"])*8; k = np.argsort(s+.45*np.minimum(dv, 60)+3*np.maximum(0, 1-l/an)); k = k[s[k] < 60]
        for k in (j for j in k if not e.hay(M[j]+f[j]*1.) and not e.hay(M[j]+f[j]*3.)):      # si en esa pared ya hay otro rotulo, al lado; si no cabe, a la siguiente
            w = min(an, l[k]-.3); ya = O.setdefault(clave(P[k], P[k]+D[k]), []); c = np.arange(w/2+.15, l[k]-w/2-.1, .25); c = np.r_[np.clip(u[k], w/2+.15, l[k]-w/2-.15), c]
            c = c[[all(abs(x_-a[0]) > (w+a[1])/2+.3 for a in ya) for x_ in c]]
            if len(c): ya.append((float(c[abs(c-u[k]).argmin()]), w, w/8, i, float(s[k]), float(dv[k]))); break
        else: malos.append(t["rotulo"])
    Q = np.vstack([v["q"] for v in e.VIAS if v["n"] in COMERCIAL]); return O, malos, {clave(p, p+g) for p, g, m_, n, (s, j) in zip(P, D, M, f, np.column_stack(cKDTree(Q).query(M))) if s < 20 and n@(Q[int(j)]-m_) > .8*s and not e.hay(m_+n*2)}
COMERCIAL = ("Avenida Aragón",)                                      # calles con comercio en casi todos los bajos (Rubén, 2026-12-30)
PARED, SIN, SEGUIDA = _paredes()
def pon(L0, L1, W, z0, n, H, RO, EN):
    """Rotulos de una pared: un cajon pegado a la fachada, encima de la puerta (o arriba, en las naves)."""
    for u, w, h, i, *_ in PARED.get(clave(W.P, W.P+W.d*W.l), []):
        z = z0+2.72 if n > 1 or H < 4.6 else z0+min(H-h-.35, 4.6)
        for M in (L0, L1): W.M = M; W.caja(RO, u-w/2, u+w/2, z, z+h, 0, .16, uv4(i), (1, 1, 1), EN, (.5, .5, .5))
        W.M = L0
def tramo(P, Q):
    if clave(P, Q) in SEGUIDA: return [(0., 1e9)]
    return [(u-w/2, u+w/2) for u, w, *_ in PARED.get(clave(P, Q), [])]
if __name__ == "__main__":
    import sys; sys.stdout.reconfigure(encoding="utf-8")
    from PIL import Image; Image.fromarray(lamina()).save("salida/caps/rotulos_tiendas.png"); print(sum(map(len, PARED.values())), "rotulos; sin pared:", SIN)
    for L in PARED.values():
        for u, w, h, i, s, v in L:
            if s > 22 or v > 25 or w < 2.4: print("revisar", T[i]["rotulo"], "a", round(s), "m del punto;", round(v), "m de la calle; ancho", round(w, 1))
