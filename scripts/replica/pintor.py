"""Dibujante 3D minimo (numba): triangulos con profundidad, sombras de sol y fachadas. Lo usa vistas.py.
Cada triangulo lleva: puntos (3x3), datos por vertice (u, v), tipo, color, color2 y (largo, plantas, semilla)."""
import numpy as np
from numba import njit, prange

@njit(cache=True)
def _recorta(P, near):
    """Corta un triangulo por el plano cercano. P: 3x5 (x, y, prof, l1, l2)."""
    o = np.empty((4, 5)); n = 0
    for i in range(3):
        a, b = P[i], P[(i+1) % 3]
        if a[2] >= near: o[n] = a; n += 1
        if (a[2] >= near) != (b[2] >= near): t = (near-a[2])/(b[2]-a[2]); o[n] = a+(b-a)*t; n += 1
    return o, n

@njit(cache=True)
def _bandas(T, R, ojo, f, W, H, orto, Z, ID, y0, y1, near):
    Q = np.empty((3, 5))
    for k in range(len(T)):
        for i in range(3):
            d0, d1, d2 = T[k, i, 0]-ojo[0], T[k, i, 1]-ojo[1], T[k, i, 2]-ojo[2]
            for c in range(3): Q[i, c] = R[c, 0]*d0+R[c, 1]*d1+R[c, 2]*d2
            Q[i, 3] = i == 1; Q[i, 4] = i == 2
        if orto: o, n = np.empty((4, 5)), 3; o[:3] = Q
        else:
            if Q[0, 2] < near and Q[1, 2] < near and Q[2, 2] < near: continue
            o, n = _recorta(Q, near)
        for i in range(n):
            w = 1. if orto else 1./o[i, 2]; o[i, 0] = W/2+f*o[i, 0]*w; o[i, 1] = H/2-f*o[i, 1]*w
            if not orto: o[i, 2] = w
        for j in range(1, n-1):
            ax, ay, bx, by, cx, cy = o[0, 0], o[0, 1], o[j, 0], o[j, 1], o[j+1, 0], o[j+1, 1]
            ar = (bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
            if abs(ar) < 1e-9: continue
            lx, hx = max(0, int(np.ceil(min(ax, bx, cx)-.5))), min(W-1, int(np.floor(max(ax, bx, cx)-.5)))
            ly, hy = max(y0, int(np.ceil(min(ay, by, cy)-.5))), min(y1-1, int(np.floor(max(ay, by, cy)-.5)))
            for y in range(ly, hy+1):
                for x in range(lx, hx+1):
                    px, py = x+.5, y+.5
                    s = ((px-ax)*(cy-ay)-(py-ay)*(cx-ax))/ar; t = ((bx-ax)*(py-ay)-(by-ay)*(px-ax))/ar
                    if s < -1e-7 or t < -1e-7 or s+t > 1+1e-7: continue
                    z = o[0, 2]+(o[j, 2]-o[0, 2])*s+(o[j+1, 2]-o[0, 2])*t
                    if orto: z = -z
                    if z > Z[y, x]: Z[y, x] = z; ID[y, x] = k

@njit(parallel=True, cache=True)
def raster(T, R, ojo, f, W, H, orto=False, near=.3, B=8):
    Z = np.full((H, W), -1e9 if orto else 0., np.float32); ID = np.full((H, W), -1, np.int32)
    for b in prange(B): _bandas(T, R, ojo, f, W, H, orto, Z, ID, H*b//B, H*(b+1)//B, near)
    return Z, ID

@njit(cache=True)
def azar(a, b, c):
    h = np.sin(a*12.9898+b*78.233+c*37.719)*43758.5453; return h-np.floor(h)

@njit(cache=True)
def ruido(x, y):
    i, j = np.floor(x), np.floor(y); a, b = x-i, y-j; a = a*a*(3-2*a); b = b*b*(3-2*b)
    return (azar(i, j, 1)*(1-a)+azar(i+1, j, 1)*a)*(1-b)+(azar(i, j+1, 1)*(1-a)+azar(i+1, j+1, 1)*a)*b

@njit(cache=True)
def fachada(u, v, L, n, s, est, c, c2, c3, o):
    """est: 0 casa, 1 bloque con franjas de color, 2 piedra (hito), 3 nave, 4 cristal. c3: color de la planta baja."""
    o[:] = c; PB = 3.7; H = 3.05
    if est == 2:
        o[:] = c*(.93+.12*azar(np.floor(u/.9+np.floor(v/.45)*.5), np.floor(v/.45), s)); return
    if est == 4:
        if v < .9 or v > n*3.05+.2: o[:] = c2; return
        o[:] = c*(.8+.35*ruido(u*.5, v*.5)); 
        if u % 1.6 < .08 or v % 1.9 < .08: o[:] = c2*.8
        return
    k = max(1., np.round(L/3.1)); w = L/k; i = np.floor(u/w); a = u-i*w-w/2
    if v < 0: o[:] = c3*.8; return
    if n <= 1 or est == 3:
        if est == 3 and v > 1: o[:] = c*(.93 if u % 1.2 < .1 else 1.); return
        if abs(a) < .55 and v < 2.2: o[:] = (.32, .24, .18); return
        return
    if v < PB:
        o[:] = c3; r = azar(i, 7, s)
        if v < .7: o[:] = c3*.82
        if r < .3 and abs(a) < min(1.25, w/2-.2) and v < 2.7: o[:] = c3*.55 if (v % .3) > .04 else c3*.4      # persiana de garaje
        elif r < .62 and abs(a) < min(1.2, w/2-.2) and .55 < v < 2.75: o[:] = (.2, .25, .3); o[:] *= .8+.5*ruido(u, v)   # escaparate
        elif abs(a) < .5 and v < 2.35: o[:] = (.36, .25, .17)
        if v > PB-.18: o[:] = c*.85
        return
    t = np.floor((v-PB)/H); b = (v-PB)-t*H
    if t >= n-1: o[:] = c*.9; return
    if est == 1 and azar(i, 3, s) < .5: o[:] = c2
    balcon = azar(i, 5, s) < .45; alto = 2.25 if balcon else 2.05; bajo = .05 if balcon else .95; an = .7 if balcon else .6
    if abs(a) < an+.1 and bajo-.1 < b < alto+.1: o[:] = .55*o+.45*np.array((.93, .91, .86))
    if abs(a) < an and bajo < b < alto:
        p = azar(i, t, s+3)
        if b > alto-(alto-bajo)*p*.8: o[:] = np.array((.80, .77, .70))*(1. if (b % .12) > .03 else .85)    # persiana
        else:
            o[:] = np.array((.17, .21, .26))*(.8+.6*ruido(u*2, v*2))
            if abs(a) < .035: o[:] = (.85, .84, .8)

@njit(parallel=True, cache=True)
def pinta(T, N, UV, K, C, C2, C3, D, ID, R, ojo, f, W, H, sol, SM, SR, Sf, Sojo, G, G0, Gr, GF, F0, Fr, PAL, niebla):
    """Color final. G/GF: planos de materiales del suelo (general y de detalle); PAL: su color."""
    I = np.empty((H, W, 3), np.float32); S = SM.shape[0]
    for y in prange(H):
        o = np.empty(3); cc = np.empty(3)
        for x in range(W):
            dc0, dc1 = (x+.5-W/2)/f, -(y+.5-H/2)/f
            d = np.empty(3)
            for c in range(3): d[c] = R[0, c]*dc0+R[1, c]*dc1+R[2, c]
            dl = np.sqrt(d[0]**2+d[1]**2+d[2]**2); al = d[2]/dl
            cielo0, cielo1, cielo2 = .80-.52*max(al, 0)**.55, .88-.36*max(al, 0)**.55, .95-.12*max(al, 0)**.55
            k = ID[y, x]
            if k < 0: I[y, x, 0] = cielo0; I[y, x, 1] = cielo1; I[y, x, 2] = cielo2; continue
            a, b, c_ = T[k, 0], T[k, 1], T[k, 2]
            e1 = b-a; e2 = c_-a; n0 = e1[1]*e2[2]-e1[2]*e2[1]; n1 = e1[2]*e2[0]-e1[0]*e2[2]; n2 = e1[0]*e2[1]-e1[1]*e2[0]
            den = n0*d[0]+n1*d[1]+n2*d[2]
            if abs(den) < 1e-12: den = 1e-12
            t = (n0*(a[0]-ojo[0])+n1*(a[1]-ojo[1])+n2*(a[2]-ojo[2]))/den
            p0, p1, p2 = ojo[0]+d[0]*t, ojo[1]+d[1]*t, ojo[2]+d[2]*t
            nn = n0*n0+n1*n1+n2*n2+1e-12; q0, q1, q2 = p0-a[0], p1-a[1], p2-a[2]
            s2 = ((e1[1]*q2-e1[2]*q1)*n0+(e1[2]*q0-e1[0]*q2)*n1+(e1[0]*q1-e1[1]*q0)*n2)/nn
            s1 = ((q1*e2[2]-q2*e2[1])*n0+(q2*e2[0]-q0*e2[2])*n1+(q0*e2[1]-q1*e2[0])*n2)/nn; s0 = 1-s1-s2
            u = UV[k, 0, 0]*s0+UV[k, 1, 0]*s1+UV[k, 2, 0]*s2; v = UV[k, 0, 1]*s0+UV[k, 1, 1]*s1+UV[k, 2, 1]*s2
            m0 = N[k, 0, 0]*s0+N[k, 1, 0]*s1+N[k, 2, 0]*s2; m1 = N[k, 0, 1]*s0+N[k, 1, 1]*s1+N[k, 2, 1]*s2; m2 = N[k, 0, 2]*s0+N[k, 1, 2]*s1+N[k, 2, 2]*s2
            ml = np.sqrt(m0*m0+m1*m1+m2*m2)+1e-9; m0 /= ml; m1 /= ml; m2 /= ml
            tipo = K[k]; o[:] = C[k]
            if tipo == 0:                                                      # suelo
                i, j = int((p0-F0[0])/Fr), int((p1-F0[1])/Fr)
                if 0 <= i < GF.shape[1] and 0 <= j < GF.shape[0]: g = GF[j, i]
                else:
                    i, j = int((p0-G0[0])/Gr), int((p1-G0[1])/Gr); g = G[min(max(j, 0), G.shape[0]-1), min(max(i, 0), G.shape[1]-1)]
                if g == 0: o[:] = C[k]*(.86+.28*ruido(p0*.9, p1*.9))
                else:
                    o[:] = PAL[g]*(.93+.14*ruido(p0*.35, p1*.35))
                    if g == 2 and (p0*.8 % 1 < .05 or p1*.8 % 1 < .05): o *= .93                            # losas
            elif tipo == 1:                                                    # fachada
                cc[:] = C[k]; fachada(u, v, D[k, 0], D[k, 1], D[k, 2], int(D[k, 3]), cc, C2[k], C3[k], o); o *= .95+.1*ruido(u*.6, v*.6)
            elif tipo == 2:                                                    # teja
                o *= .86+.2*ruido(p0*1.3, p1*1.3); o *= 1.04 if (u*4 % 1) < .55 else .84
            elif tipo == 3: o *= .92+.16*ruido(p0*.5, p1*.5)                   # cubierta plana o pared ciega
            elif tipo == 4: o *= .45+.62*ruido(p0*3.1+p1*1.3, p2*3.3-p1*2.2)+.5*ruido(p1*5.7-p2*2.9, p0*5.1+p2*4.3)     # hojas
            elif tipo == 5:                                                    # barandilla
                if (u % .14) > .045 and .05 < v < .92: o[:] = C2[k]*.75
            sh = max(0., m0*sol[0]+m1*sol[1]+m2*sol[2]) if tipo != 4 else .35+.65*max(0., m0*sol[0]+m1*sol[1]+m2*sol[2])
            if sh > 0:
                w0, w1, w2 = p0+m0*.12-Sojo[0], p1+m1*.12-Sojo[1], p2+m2*.12-Sojo[2]
                sx = S/2+Sf*(SR[0, 0]*w0+SR[0, 1]*w1+SR[0, 2]*w2); sy = S/2-Sf*(SR[1, 0]*w0+SR[1, 1]*w1+SR[1, 2]*w2); sz = -(SR[2, 0]*w0+SR[2, 1]*w1+SR[2, 2]*w2); l = 0.; q = 0
                for jj in range(-1, 2):
                    for ii in range(-1, 2):
                        i, j = int(sx+ii*.8), int(sy+jj*.8); q += 1
                        if not (0 <= i < S and 0 <= j < S) or SM[j, i] < sz+.25+.6/Sf: l += 1
                sh *= l/q
            amb = .40+.16*m2; lr = amb*.92+sh*.86; lg = amb+sh*.80; lb = amb*1.12+sh*.68
            ni = 1-np.exp(-(t*dl)/niebla)
            I[y, x, 0] = o[0]*lr*(1-ni)+.80*ni; I[y, x, 1] = o[1]*lg*(1-ni)+.87*ni; I[y, x, 2] = o[2]*lb*(1-ni)+.94*ni
    return I
