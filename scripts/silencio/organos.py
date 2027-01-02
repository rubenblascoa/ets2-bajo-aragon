"""Organos de Montoro: muralla de agujas verticales de caliza, a la izquierda de la A-1702 bajando desde Ejulve, al otro lado del Guadalope.
Forma propia, hecha mirando fotos libres de Wikimedia Commons (no se copia ninguna) y el sitio, con el MDT25 del IGN. El alto real pasa de 200 m; aqui unos 50, mas de lo que tocaria a 1:19,9 (10 m), para que domine la carretera. Lo usa montar.py"""
import numpy as np
import pueblos as P, fabrica as FA, fachada
RO = len(FA.MAT); FA.MAT.append("roca|1"); fachada.CAPAS.append(1)
VIA, DESDE, HASTA = ("A-1702", "ejulve", "cantavieja"), 455., 665.
GRIS, OCRE, MATA = np.array((.92, .90, .86)), np.array((1.18, .98, .74)), np.array((.60, .58, .44))
def perfil(u): return 20+32*np.exp(-((u-.42)/.24)**2)+15*np.exp(-((u-.80)/.11)**2)+4*np.sin(u*31)      # alto de la cresta a lo largo de la muralla: pico grande y otro menor
def sitio(f, s, w): t = P.rumbo(f, s); return f(s)+np.array([-t[1], t[0]])*w
#        separacion  alto   paso  medio ancho a lo largo y a lo hondo
FILAS = [(25., .58, 5.4, 6.2, 4.2), (34., .84, 6.6, 7.6, 5.6), (44., 1.06, 8., 9.4, 7.)]
def aguja(L, c, z0, H, a, b, giro, r, lados, tono):
    """Una aguja maciza: prisma casi vertical de lados desiguales, cerrado por arriba con la punta rota. Cerrado del todo: se ve bien desde cualquier sitio."""
    t = np.linspace(0, 2*np.pi, lados, endpoint=False)+r.uniform(-.18, .18, lados); R = np.where(np.arange(lados) % 2, r.uniform(.62, .84, lados), r.uniform(.92, 1.12, lados)); cg, sg = np.cos(giro), np.sin(giro)
    v = np.array([0, .22, .46, .68, .85, 1.]) if lados > 7 else np.array([0, .5, .85, 1.]); an = np.interp(v, [0, .5, .85, 1], [1.08, 1., .84, .50]); inc = r.uniform(-.035, .035, 2)*H; corte = r.uniform(-1, 1, 2)*.16*H; A = []
    for k, (q, e) in enumerate(zip(v, an)):
        m = R*e*(1+(r.uniform(-.09, .09, lados) if 0 < k < len(v)-1 else 0)); x, y = np.cos(t)*m*a, np.sin(t)*m*b; z = q*H+(x/a*corte[0]+y/b*corte[1]+r.uniform(-.09, .09, lados)*H)*(q > .8)*q; A.append(np.c_[c[0]+x*cg-y*sg+inc[0]*q, c[1]+x*sg+y*cg+inc[1]*q, z0+z])
    w = np.r_[0, np.cumsum(np.hypot(*(np.roll(A[0], -1, 0)-A[0])[:, :2].T))]/7
    for k in range(len(A)-1):
        for i in range(lados):
            j = (i+1) % lados; q = [A[k][i], A[k][j], A[k+1][j], A[k+1][i]]; L.quad(RO, q, [(w[i], -q[0][2]/7), (w[i+1], -q[1][2]/7), (w[i+1], -q[2][2]/7), (w[i], -q[3][2]/7)], tono*(.80+.20*v[k]+(.10 if i % 2 else -.06)))
    P_ = np.r_[A[-1][:, :2].mean(0), A[-1][:, 2].max()+.02*H]
    for i in range(lados): a_, b_ = A[-1][i], A[-1][(i+1) % lados]; L.quad(RO, [a_, b_, P_, P_], [(w[i], 0), (w[i+1], 0), (w[i]+.3, -.5), (w[i]+.3, -.5)], tono*1.05)
def agujas():
    """Sitio y forma de todas: siempre las mismas. -> [(fila, metros, separacion, alto, medio ancho, medio fondo, giro, semilla)]"""
    r = np.random.default_rng(45); S = []
    for n, (w, k, paso, a, b) in enumerate(FILAS):
        s = DESDE+6+n*2
        while s < HASTA-6:
            u = (s-DESDE)/(HASTA-DESDE); g = np.clip(min(u, 1-u)*6, .22, 1); e = r.uniform(.8, 1.3); S.append((n, s, w+r.uniform(-2.2, 2.2), perfil(u)*k*g*(r.uniform(.62, .84) if r.random() < .45 else r.uniform(.86, 1.14)), a*e*(.55+.45*g), b*r.uniform(.85, 1.2)*(.55+.45*g), r.uniform(-.35, .35), int(r.integers(1 << 30)))); s += paso*e*r.uniform(.85, 1.1)*(.6+.4*g)
    return S
def trozo(a):
    """Un tercio de la muralla, con su version de lejos."""
    i, N = a; f, _ = P.linea(P.nuestro(*VIA)); s0, s1 = (DESDE+(HASTA-DESDE)*x for x in (i/N, (i+1)/N)); S = np.linspace(s0, s1, 40); P.prepara(np.array([sitio(f, s, w) for s in S for w in (-10, 190)])); alt = P.e.alt; A = np.array([sitio(f, s, w) for s in S for w in (24, 70)]); o = FA.origen(A); Ls = FA.Pieza(o), FA.Pieza(o)
    for L, lados in ((Ls[0], 10), (Ls[1], 6)):
        for n, s, w, H, a_, b_, g, sem in agujas():
            if not s0 <= s < s1: continue
            c = sitio(f, s, w); T = P.rumbo(f, s); z0 = min(alt(sitio(f, s+x, w+y)) for x in (-a_, 0, a_) for y in (-b_, 0, b_))-2.; x = np.sin(s*.061+n*2.1)*.5+np.sin(s*.17+n)*.5; aguja(L, c, z0, H+2, a_, b_, np.arctan2(T[1], T[0])+g, np.random.default_rng(sem), lados, GRIS*(1-max(0, x)*.9)+OCRE*max(0, x)*.9)
            if L is Ls[0] and n == 0: L.c.append([*map(float, c), float(z0+H/2), *map(float, T), float(a_*1.9), float(H), float(b_*1.7)])
        # la ladera de detras, en malla recta (siguiendo la curva de la carretera se cruzaba consigo misma): sube hasta media altura de las agujas y baja a cero por todos lados
        D = [(s, sitio(f, s, w), H) for n, s, w, H, *_ in agujas() if n == 2]; C_ = np.array([d[1] for d in D]); HC = np.array([d[2] for d in D]); SC = np.array([d[0] for d in D]); eje = np.array([f(s) for s in np.arange(DESDE-60, HASTA+60, 3.)]); pa = 8. if lados > 7 else 16.
        m0 = np.floor((C_.min(0)-85)/16)*16; nx, ny = (np.ceil((C_.max(0)+85-m0)/16)*16/pa).astype(int)+1; X = np.stack(np.meshgrid(m0[0]+np.arange(nx)*pa, m0[1]+np.arange(ny)*pa, indexing="ij"), -1); d = np.hypot(*(X[:, :, None]-C_).transpose(3, 0, 1, 2)); W = np.exp(-(d/14)**2/2)+1e-12; cerca = d.argmin(2)
        q = np.clip(1-d.min(2)/78, 0, 1); via = np.hypot(*(X[:, :, None]-eje).transpose(3, 0, 1, 2)).min(2); h = .62*(W*HC).sum(2)/W.sum(2)*q*q*(3-2*q)*np.clip((via-40)/10, 0, 1); h *= 1+.06*np.sin(X[..., 0]*.21)*np.cos(X[..., 1]*.17); h[h < .6] = 0
        for a in range(nx-1):
            for b in range(ny-1):
                k = ((a, b), (a+1, b), (a+1, b+1), (a, b+1))
                if max(h[c] for c in k) <= 0 or not s0 <= SC[cerca[a, b]] < s1: continue
                p = [np.array([*X[c], alt(X[c])+(h[c] if h[c] > 0 else -1.5)]) for c in k]; L.quad(RO, p, [(v[0]/7, v[1]/7) for v in p], MATA)
    return FA.empaqueta(f"sil_org{i}", A, *Ls, 1)
