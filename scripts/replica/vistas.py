"""Imagenes de como seria la replica a tamaño real. SIMULACION: no son capturas del juego. -> salida/replica/*.png
Uso: python scripts/replica/vistas.py [vista ...]"""
import sys, time, os
os.environ.setdefault("NUMBA_NUM_THREADS", "8")                    # deja libre medio PC
sys.path[:0] = ["scripts/replica"]
import numpy as np, escena as e, pintor as p, monumentos
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SOL = np.array([.52, -.55, .72]); SOL /= np.linalg.norm(SOL)
def base(d, arriba=(0, 0, 1.)):
    d = np.asarray(d, float)/np.linalg.norm(d); r = np.cross(d, arriba); r /= np.linalg.norm(r); return np.array([r, np.cross(r, d), d])
def mundo(c, detalle):
    M = e.Malla(); [getattr(M, a).append(v.astype(float) if a != 'k' else v.astype(int)) for a, v in zip(('t', 'n', 'u', 'k', 'c', 'c2', 'c3', 'd'), e.guardado('ciudad', e.ciudad))]
    monumentos.torreones(M); monumentos.fuente72(M)
    if detalle: e.edificios(M, c)
    P, R, C = e.arboles(); e.bosque(M, P, R, C, c if detalle else None)
    for x, y in ((16, -9.3), (26, 21), (34.5, 26.3), (41, 31), (49, 37)): e.cipres(M, e.PC+np.array([x, y]))
    e.mata(M, e.PC+np.array([-1., 1.]), 3.4, 1.6); e.bandera(M, e.ll(41.05124, -.12702))
    if detalle: e.mobiliario(M, c)
    return M.junta()
# nombre: (titulo, centro, ojo (x, y, alto sobre el suelo), mira (x, y, alto), campo en grados, radio de sombra, detalle)
PC, TO, SM = e.PC, e.TO, e.SM_; GL = e.ll(41.05205, -.1375)
_a = next(v["q"] for v in e.VIAS if "Andrade" in v["n"] and not v["un"] and np.hypot(*(v["q"]-GL).T).min() < 30); _d = np.hypot(*(_a-GL).T)
AN = _a[np.abs(_d-24).argmin()], _a[np.abs(_d-75).argmin()]            # en su carril, mirando paseo arriba
VISTAS = {
 "ciudad": ("Alcañiz entero a tamaño real, desde el sureste", (0, 0), (1050, -1250, 620), (60, 40, 0), 52, 1300, False),
 "constitucion": ("Plaza Constitución, llegando por la avenida", PC, (*(PC+(-47, -36)), 3.2), (*(PC+(8, 8)), 4.5), 72, 170, True),
 "constitucion_aire": ("Plaza Constitución y plaza de toros", PC, (*(PC+(-75, -95)), 62), (*(PC+(28, 28)), 0), 58, 230, True),
 "toros": ("Plaza de toros", TO, (*(TO+(-62, 8)), 3.4), (*(TO+(-14, 6)), 5), 66, 170, True),
 "glorieta": ("Paseo Andrade y parque de La Glorieta", GL, (*(GL+(-45, -95)), 60), (*(GL+(35, 45)), 0), 60, 240, True),
 "andrade": ("Paseo Andrade, junto al parque de La Glorieta", GL, (*AN[0], 3.2), (*AN[1], 4.), 74, 170, True),
 "planta": ("", (500, 192), (500, 191.9, 2600), (500, 192, 0), 5.9, 230, True),
 "torreones": ("Los torreones del Corcho", (-268, -10), (-252, -72, 2.6), (-272, 5, 5.), 68, 150, True),
 "fuente": ("Fuente de los 72 caños", monumentos.FU, (-411, 217, 2.6), (-404.5, 233, 1.2), 74, 90, True),
 "casco": ("Casco antiguo y Santa María", SM, (*(SM+(210, -40)), 95), (*(SM+(-30, -40)), 8), 58, 330, True),
}
LUZ = {"planta": (.42, -.38, .8), "toros": (-.62, -.35, .62), "andrade": (-.35, -.6, .7)}
_c = {}
def pinta(n, W=1600, H=900, ss=2):
    tit, c, ojo, mira, campo, rs, det = VISTAS[n]; c = np.asarray(c, float); t0 = time.time(); k = tuple(c) if det else 0
    if k not in _c: _c[k] = mundo(c, det)
    T, N, U, K, C, C2, C3, D = _c[k]
    ojo = np.array([ojo[0], ojo[1], ojo[2]+e.alt(ojo[:2])]); mira = np.array([mira[0], mira[1], mira[2]+e.alt(mira[:2])])
    R = base(mira-ojo, (0, 1., 0) if abs((mira-ojo)[2]) > 50*np.hypot(*(mira-ojo)[:2]) else (0, 0, 1.)); w, a = W*ss, H*ss; f = w/2/np.tan(np.radians(campo/2))
    SOL = np.array(LUZ.get(n, (.52, -.55, .72))); SOL = SOL/np.linalg.norm(SOL); cs = np.array([*(c+(mira[:2]-c)*.5), e.alt(c)]); SR = base(-SOL); S = 4096; Sf = S/2/rs
    SM_, _ = p.raster(T, SR, cs, Sf, S, S, True, .3, 12); Z, ID = p.raster(T, R, ojo, f, w, a, False, .3, 12)
    if "g" not in _s: _s["g"] = e.guardado("suelo", lambda: e.suelo((0, 0), 1390, .5))
    pie = ojo[2]-e.alt(ojo[:2]) < 8; rd, rs_ = (100, .045) if pie else (260, .1); q = (ojo[:2]*.55+mira[:2]*.45+(mira[:2]-ojo[:2])/np.hypot(*(mira[:2]-ojo[:2]))*45) if pie else c; k = (*q, pie)
    if det and k not in _s: _s[k] = e.suelo(q, rd, rs_)
    G0, g0 = _s["g"]; GF, f0 = _s[k] if det else (np.zeros((1, 1), np.uint8), np.array([1e9, 1e9]))
    G0, g0 = G0.astype(np.uint8), np.asarray(g0, float); I = p.pinta(T, N, U, K, C, C2, C3, D, ID, R, ojo, f, w, a, SOL, SM_, SR, Sf, cs, G0, g0, .5, GF, f0, rs_, e.PAL, 1e7 if n == 'planta' else 26000. if not det else 9000.)
    I = np.clip(I, 0, 1.6); I = np.clip(I*1.12, 0, 1)**(1/1.32); I = I*.82+I*I*(3-2*I)*.18; I = Image.fromarray((np.clip(I, 0, 1)*255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    I.save(f"salida/replica/{n}.png"); print(n, len(T), "triangulos", round(time.time()-t0, 1), "s", flush=True)
_s = {}
if __name__ == "__main__":
    for n in sys.argv[1:] or VISTAS: pinta(n)
