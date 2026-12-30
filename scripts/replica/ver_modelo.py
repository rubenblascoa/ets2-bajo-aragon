"""Pinta de frente las fachadas de modelos.bin con las texturas del juego (salida/tex*, fuera de git), para revisar recortes sin abrir el juego.
No imita la luz del juego. Uso: python scripts/replica/ver_modelo.py <salida.jpg> <modelo>:<rumbo en grados> ..."""
import struct, sys, numpy as np, os
from PIL import Image
sys.path[:0] = ["scripts/replica"]; from ver_dds import abre
from fachada import MAT, CAPAS
T = dict(rotulo="rotulo", muro="plaster_gs_01", sillar="piedra", tejado="teja", huecos="huecos", baranda="balcony_railing_ibe", lejos="lejos", marcos="window_frames_01", vidrio="window_interior_01", maderas="shutters_doors_01", puertas="doors_00", persiana="blinds_01", cables="wires_01", chapa="metal_gs_01", toldo="awning_01", clima="electro_00", iamod="iamod_building_01")
_c = {}
def tex(n):
    if n not in _c:
        f = next(p for d in ("salida/tex2", "salida/tex", "mod/model/ba11") if os.path.exists(p := f"{d}/{T[n]}.dds")); _c[n] = np.asarray(abre(f)).astype(np.float32)/255
    return _c[n]
def lee(nombres):
    r = open(os.environ.get("BA11_MODELOS", "salida/replica/modelos.bin"), "rb"); I = lambda k=1: struct.unpack(f"<{k}i", r.read(4*k)); [r.read(I()[0]) for _ in range(I()[0])]; o = {}
    for _ in range(I()[0]):
        nom = r.read(I()[0]).decode(); P = []
        for l in range(I()[0]):
            for _ in range(I()[0]):
                m, nv, nt = I(3); A = 6+2*CAPAS[m]; g = nv*A*4+nv*4+nt*6
                if l == 0 and nom in nombres: b = r.read(g); P.append((m, np.frombuffer(b, "<f4", nv*A).reshape(nv, A), np.frombuffer(b, np.uint8, nv*4, nv*A*4).reshape(nv, 4)/255., np.frombuffer(b, "<u2", nt*3, nv*A*4+nv*4).reshape(nt, 3)))
                else: r.seek(g, 1)
        if nom in nombres: o[nom] = P
    return o
def pinta(P, rumbo, ancho=1500, px=38.):
    a = np.radians(rumbo); f = np.array([np.sin(a), 0, -np.cos(a)]); d = np.array([np.cos(a), 0, np.sin(a)])      # f: de donde se mira; d: hacia la derecha
    X = np.vstack([p[1][:, :3] for p in P]); W, H = int(min(ancho, np.ptp(X@d)*px)), int(min(1100, (X[:, 1].max()+1)*px)); x0 = np.median(X@d)-W/px/2; im = np.full((H, W, 3), (.62, .76, .92), np.float32); zb = np.full((H, W), -1e9, np.float32)
    for m, V, C, I in sorted(P, key=lambda p: p[0] in (6, 11)):
        n = MAT[m].split("|")[0]; t = tex(n); h, w = t.shape[:2]
        for q in I:
            v = V[q]; N = v[0, 3:6]
            if N@f < .02: continue
            sx, sy, z = (v[:, :3]@d-x0)*px, H-1-(v[:, 1])*px, v[:, :3]@f; i0, i1, j0, j1 = max(0, int(sx.min())), min(W-1, int(sx.max())+1), max(0, int(sy.min())), min(H-1, int(sy.max())+1)
            if i1 <= i0 or j1 <= j0: continue
            x, y = np.meshgrid(np.arange(i0, i1)+.5, np.arange(j0, j1)+.5); D = (sy[1]-sy[2])*(sx[0]-sx[2])+(sx[2]-sx[1])*(sy[0]-sy[2])
            if abs(D) < 1e-6: continue
            a_ = ((sy[1]-sy[2])*(x-sx[2])+(sx[2]-sx[1])*(y-sy[2]))/D; b_ = ((sy[2]-sy[0])*(x-sx[2])+(sx[0]-sx[2])*(y-sy[2]))/D; c_ = 1-a_-b_; ok = (a_ >= -1e-4) & (b_ >= -1e-4) & (c_ >= -1e-4); Z = a_*z[0]+b_*z[1]+c_*z[2]; ok &= Z > zb[j0:j1, i0:i1]-.001
            if not ok.any(): continue
            B = np.stack([a_[ok], b_[ok], c_[ok]], 1); uv = B@v[:, 6:]; mu = lambda t, u: t[(u[:, 1]*t.shape[0]).astype(int) % t.shape[0], (u[:, 0]*t.shape[1]).astype(int) % t.shape[1]]; s = mu(t, uv); c = B@C[q]
            col = s[:, :3]**2.2*c[:, :3]*2
            if CAPAS[m] == 3: k = mu(tex("iamod"), uv[:, 4:])[:, :3]**2.2; col = col*(c[:, 3:]+(1-c[:, 3:])*k)
            col = np.clip(col*(.55+.45*abs(N@f)), 0, 1)**(1/2.2); yy, xx = np.nonzero(ok); yy += j0; xx += i0
            al = s[:, 3] if n in ("marcos", "baranda", "cables") else np.ones(len(s)); k = al > .5 if n == "baranda" else al > .02; al = al[:, None] if n != "baranda" else np.ones((len(s), 1)); im[yy[k], xx[k]] = im[yy[k], xx[k]]*(1-al[k])+col[k]*al[k]; zb[yy[k], xx[k]] = Z[ok][k]
    return Image.fromarray((im*255).astype(np.uint8))
if __name__ == "__main__":
    A = [a.split(":") for a in sys.argv[2:]]; M = lee({a[0] for a in A}); L = [pinta(M[n], float(g)) for n, g in A]; H = Image.new("RGB", (max(i.width for i in L), sum(i.height+6 for i in L))); y = 0
    for i in L: H.paste(i, (0, y)); y += i.height+6
    H.save(sys.argv[1], quality=90); print(H.size)
