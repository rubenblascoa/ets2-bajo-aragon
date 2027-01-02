"""Texturas propias de los edificios de Alcañiz (dibujadas aqui, sin fotos ni archivos de nadie). -> mod/model/ba11/*.dds, .tobj y .mat
Uso: python scripts/replica/texturas.py"""
import os, struct, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
D = "mod/model/ba11"; rng = np.random.default_rng(11)
def nube(n, m, s):                                                   # ruido suave que casa por los bordes
    a = nd.gaussian_filter(rng.standard_normal((m, n)), s, mode="wrap"); return a/a.std()
def bloques(A):
    h, w = A.shape[:2]; return A.reshape(h//4, 4, w//4, 4, -1).swapaxes(1, 2).reshape(-1, 16, A.shape[2])
def bc1(P):
    """Bloques de 4x4 con dos colores extremos y dos intermedios (DXT1)."""
    lo, hi = P.min(1), P.max(1); c = P-P.mean(1, keepdims=True); k = np.argmax(P.var(1), 1); s = np.einsum("bik,bi->bk", c, c[np.arange(len(P)), :, k]); a, b = np.where(s >= 0, hi, lo), np.where(s >= 0, lo, hi)
    q = lambda v: (np.round(v[:, 0]*31/255).astype(np.uint32) << 11) | (np.round(v[:, 1]*63/255).astype(np.uint32) << 5) | np.round(v[:, 2]*31/255).astype(np.uint32)
    x, y = q(a), q(b); m = x < y; x, y = np.where(m, y, x), np.where(m, x, y); un = lambda v: np.stack([(v >> 11)*255/31, ((v >> 5) & 63)*255/63, (v & 31)*255/31], 1)
    A, B = un(x), un(y); C = np.stack([A, B, (2*A+B)/3, (A+2*B)/3], 1); i = ((P[:, :, None]-C[:, None])**2).sum(3).argmin(2); i[x == y] = 0
    return np.concatenate([np.stack([x, y], 1).astype("<u2").view(np.uint8), (i.astype(np.uint32) << (2*np.arange(16, dtype=np.uint32))).sum(1).astype("<u4")[:, None].view(np.uint8)], 1)
def bc3a(P):
    a, b = P.max(1), P.min(1); b = np.where(a == b, np.maximum(b-1, 0), b); a = np.where(a == b, b+1, a); C = np.stack([a, b]+[((7-k)*a+k*b)/7 for k in range(1, 7)], 1)
    i = np.abs(P[:, :, None]-C[:, None]).argmin(2).astype(np.uint64); v = (i << (3*np.arange(16, dtype=np.uint64))).sum(1); return np.concatenate([np.stack([a, b], 1).astype(np.uint8), v.astype("<u8")[:, None].view(np.uint8)[:, :6]], 1)
def dds(n, im, borde="wrap"):
    im = np.asarray(im, np.uint8); al = im.shape[2] == 4; h, w = im.shape[:2]; o, k = [], 0; I = Image.fromarray(im)
    while True:
        s = max(4, w >> k), max(4, h >> k); a = np.asarray(I.resize(s, Image.BOX) if k else I).astype(np.int32)
        P = bloques(a); c = bc1(P[..., :3].astype(float)); o.append((np.concatenate([bc3a(P[..., 3]), c], 1) if al else c).tobytes()); k += 1
        if (w >> k) < 1 and (h >> k) < 1: break
    cab = struct.pack("<4s7I44x2I4s5I5I", b"DDS ", 124, 0xA1007, h, w, len(o[0]), 0, k, 32, 4, b"DXT5" if al else b"DXT1", 0, 0, 0, 0, 0, 0x401008, 0, 0, 0, 0)
    open(f"{D}/{n}.dds", "wb").write(cab+b"".join(o)); print(n, im.shape, len(cab), sum(map(len, o)))
def mat(n, efecto="eut2.dif.spec.rfx", spec=.02, brillo=8, tex=None):
    open(f"{D}/{n}.mat", "w", newline="\n").write(f'''effect : "{efecto}" {{
	additional_ambient : 0.000000
	diffuse : {{ 1.000000 , 1.000000 , 1.000000 }}
	reflection : 0.000000
	shininess : {brillo:.6f}
	specular : {{ {spec:.6f} , {spec:.6f} , {spec:.6f} }}
	texture : "texture_base" {{
		source : "/model/ba11/{tex or n}.tobj"
		sampler : default
	}}
}}
''')
def scs(n, efecto, tex, spec=1., brillo=65, refl=0., mas=""):
    """Material que usa las texturas del propio juego por su ruta (decision 031): efectos, brillos y nombres, los de los edificios de SCS (ba11 materiales)."""
    T = "".join(f'''	texture : "texture_{k}" {{
		source : "{v}"
{"		mip_filter : none" + chr(10) + "".join(f"		{q}_address : clamp" + chr(10) for q in "uvw") if k == "reflection" else "		sampler : default" + chr(10)}	}}
''' for k, v in tex.items())
    open(f"{D}/{n}.mat", "w", newline="\n").write(f'''effect : "{efecto}" {{
	additional_ambient : 0.000000
	diffuse : {{ 1.000000 , 1.000000 , 1.000000 }}
{mas or f"	reflection : {refl:.6f}" + chr(10)}	shininess : {brillo:.6f}
	specular : {{ {spec:.6f} , {spec:.6f} , {spec:.6f} }}
{T}}}
''')
def materiales_scs():
    t, e = "/material/tiled/", "/material/special/"; tres = "eut2.dif.spec.mult.dif.spec.iamod.dif.spec"; I = {"iamod": t+"iamod_building_01.tobj"}
    scs("muro", tres+".tsnmapuv.rfx", {"base": t+"plaster_gs_01.tobj", **I, "mult": t+"plaster_over_01.tobj", "nmap": t+"plaster_gs_01_nrm.tobj"})
    scs("chapa", tres+".tsnmapuv.rfx", {"base": t+"metal_gs_01.tobj", **I, "mult": t+"metal_over_01.tobj", "nmap": t+"metal_gs_01_nrm.tobj"}, refl=.1)
    scs("sillar", tres+".rfx", {"base": "/model/ba11/piedra.tobj", **I, "mult": t+"plaster_over_01.tobj"}, .05); scs("tejado", tres+".rfx", {"base": "/model/ba11/teja.tobj", **I, "mult": t+"roof_over_01.tobj"}, .05)
    scs("maderas", "eut2.dif.spec.tsnmapuv.rfx", {"base": e+"shutters_doors_01.tobj", "nmap": e+"shutters_doors_01_nrm.tobj"}); scs("puertas", "eut2.dif.spec.rfx", {"base": e+"doors_00.tobj"}, .3)
    scs("clima", "eut2.dif.spec.tsnmapuv.rfx", {"base": e+"electro_00.tobj", "nmap": e+"electro_00_nrm.tobj"}); scs("persiana", "eut2.dif.spec.rfx", {"base": e+"blinds_01.tobj"}, .2)
    scs("baranda", "eut2.dif.spec.a.rfx", {"base": t+"balcony_railing_ibe.tobj"}, 0., 4); scs("toldo", "eut2.dif.spec.a.rfx", {"base": e+"awning_01.tobj"}, .1)
    scs("marcos", "eut2.dif.spec.decal.over.rfx", {"base": e+"window_frames_01.tobj"}, 0., 4, mas="	reflection : 0.000000\n	queue_bias : 0\n"); scs("cables", "eut2.dif.spec.decal.over.rfx", {"base": t+"wires_01.tobj"}, .08, 60, mas="	reflection : 0.000000\n	queue_bias : 0\n")
    v = e+"window_interior_01.tobj"; scs("vidrio", "eut2.window.day.rfx", {"base": v, "lightmap": v, "reflection": "/material/environment/building_reflection/building_ref.tobj"}, .258545, mas="	fresnel : { 0.200000 , 0.900000 }\n")
def rgb(g, tono=(1, 1, 1)): return np.clip(np.dstack([g*t for t in tono])*255, 0, 255)
# --- lisas: gris claro; el color lo pone cada edificio en sus vertices
def enlucido(): return rgb(np.clip(.86+.018*nube(512, 512, 14)+.016*nube(512, 512, 2)+.012*nube(512, 512, .7), 0, 1))
def piedra():
    n = 512; g = np.full((n, n), .80)+.03*nube(n, n, 3)+.03*nube(n, n, 1); f = 8
    for i in range(f):
        y0 = i*n//f; k = 4; d = rng.integers(0, 60)+(n//k//2)*(i % 2)
        for j in range(k): x = np.arange(d+j*n//k, d+(j+1)*n//k) % n; g[y0:y0+n//f, x] += rng.normal(0, .045); g[y0:y0+n//f, (d+j*n//k) % n] -= .2; g[y0:y0+n//f, (d+j*n//k+1) % n] -= .1
        g[y0:y0+2] -= .2
    return rgb(np.clip(g, 0, 1))
def teja():
    n = 512; y, x = np.mgrid[0:n, 0:n]/n; c, f = 10, 8; u = x*c % 1; v = y*f % 1; g = .80+.17*np.sin(np.pi*u)**.7-.42*(u < .10)-.33*np.clip(1-v/.10, 0, 1)-.05*v
    r = rng.normal(0, .055, (f, c)); g += r[(y*f).astype(int) % f, (x*c).astype(int) % c]+.02*nube(n, n, 1); return rgb(np.clip(g, .1, 1))
# --- huecos: 16 dibujos de 256 x 512 en una lamina de 4096 x 512
HUECOS = "ventana ventana_media persiana balconera balconera_persiana puerta garaje escaparate cristal contraventana puerta_hierro garaje_madera reja banco toldo portal".split()
def huecos():
    H = Image.new("RGB", (4096, 512))
    for i, n in enumerate(HUECOS):
        c = Image.new("RGB", (256, 512), "#2A3238"); d = ImageDraw.Draw(c); marco = "#D9D5CB"
        gr = Image.fromarray(np.clip(np.linspace(1.25, .75, 512)[:, None, None]*np.array((44, 54, 62))*np.ones((512, 256, 1)), 0, 255).astype(np.uint8)); c.paste(gr)
        if n.startswith(("ventana", "balconera")):
            d.polygon([(30, 0), (110, 0), (20, 512), (-60, 512)], fill="#3B4852"); d.rectangle((14, 14, 60, 498), fill="#8B8E8C"); d.rectangle((196, 14, 242, 498), fill="#83878A")       # visillos
            for r in ((0, 0, 255, 13), (0, 498, 255, 511), (0, 0, 13, 511), (242, 0, 255, 511), (118, 0, 137, 511)): d.rectangle(r, fill=marco)
            d.line((117, 0, 117, 511), fill="#77756F"); d.line((14, 14, 14, 498), fill="#77756F")
            if n.startswith("balconera"): d.rectangle((14, 400, 241, 412), fill=marco)
        if "media" in n or "persiana" in n:
            for y in range(0, {"ventana_media": 230, "balconera_persiana": 330}.get(n, 512), 16): d.rectangle((8, y, 247, y+15), fill="#D8D2C4"); d.line((8, y+14, 247, y+14), fill="#8E897D", width=3); d.line((8, y+1, 247, y+1), fill="#EAE5D9", width=2)
        if n == "puerta":
            d.rectangle((0, 0, 255, 511), fill="#5B3B24"); [d.rectangle(r, fill="#6E4A2E", outline="#3A2415", width=5) for r in ((22, 30, 116, 210), (140, 30, 234, 210), (22, 240, 116, 480), (140, 240, 234, 480))]; d.rectangle((125, 0, 131, 511), fill="#2E1C10"); d.ellipse((136, 250, 150, 264), fill="#C9A75A")
        if n == "garaje":
            for y in range(0, 512, 32): d.rectangle((0, y, 255, y+31), fill="#B9B7B0"); d.line((0, y+29, 255, y+29), fill="#77756F", width=5); d.line((0, y+2, 255, y+2), fill="#D2D0CA", width=3)
            d.rectangle((0, 0, 7, 511), fill="#8D8B85"); d.rectangle((248, 0, 255, 511), fill="#8D8B85")
        if n == "escaparate":
            d.polygon([(60, 0), (150, 0), (40, 512), (-50, 512)], fill="#40505B"); d.rectangle((20, 330, 235, 470), fill="#5A5048"); [d.rectangle((30+k*42, 300+(k*37) % 50, 60+k*42, 400), fill=q) for k, q in enumerate(("#8A5A44", "#A08B5E", "#5E7A6B", "#94606A", "#6F7FA0"))]
            for r in ((0, 0, 255, 60), (0, 470, 255, 511), (0, 0, 9, 511), (246, 0, 255, 511)): d.rectangle(r, fill="#6B6F72")
            d.rectangle((0, 0, 255, 52), fill="#C8C6BF")
        if n == "cristal": d.rectangle((0, 0, 255, 511), fill="#26365A"); d.polygon([(0, 0), (150, 0), (30, 512), (0, 512)], fill="#33466F"); [d.rectangle(r, fill="#8C96A8") for r in ((0, 0, 9, 511), (0, 0, 255, 7), (0, 250, 255, 257))]
        if n == "contraventana":
            for x in (0, 128):
                d.rectangle((x+3, 0, x+124, 511), fill="#5E4630", outline="#33241A", width=6)
                for y in range(26, 490, 15): d.rectangle((x+20, y, x+108, y+9), fill="#6E5439"); d.line((x+20, y+10, x+108, y+10), fill="#3A2A1C", width=3)
        if n in ("puerta_hierro", "portal"):
            d.rectangle((0, 0, 255, 511), fill="#2E3A3F"); [d.rectangle(r, fill="#47585F") for r in ((20, 24, 118, 330), (138, 24, 236, 330))]; [d.rectangle((x, 24, x+5, 330), fill="#1D2325") for x in range(34, 236, 26)]; d.rectangle((20, 350, 236, 490), outline="#1D2325", width=6)
        if n == "garaje_madera":
            for x in range(0, 256, 22): d.rectangle((x, 0, x+21, 511), fill="#6A4A2F"); d.line((x, 0, x, 511), fill="#3C2818", width=3)
            d.rectangle((0, 80, 255, 96), fill="#4F3520"); d.rectangle((0, 400, 255, 416), fill="#4F3520"); d.rectangle((126, 0, 130, 511), fill="#2A1B10")
        if n == "reja": d.rectangle((14, 14, 241, 498), fill="#313B42"); [d.rectangle((x, 0, x+6, 511), fill="#17191B") for x in range(12, 250, 30)]; [d.rectangle((0, y, 255, y+6), fill="#17191B") for y in (90, 250, 410)]
        if n in ("banco", "toldo"):
            d.rectangle((0, 0, 255, 511), fill="#2F3B43"); d.polygon([(90, 0), (170, 0), (60, 512), (-20, 512)], fill="#40505A"); d.rectangle((0, 0, 255, 90), fill="#2F6B4A" if n == "banco" else "#8A2F2B"); [d.rectangle(r, fill="#7D8284") for r in ((0, 90, 8, 511), (247, 90, 255, 511), (120, 90, 128, 511), (0, 490, 255, 511))]
            if n == "toldo": [d.rectangle((x, 0, x+16, 90), fill="#D9CDB5") for x in range(0, 256, 32)]
        H.paste(c, (i*256, 0))
    a = np.asarray(H).astype(float); return np.clip(a*(1+.02*nube(4096, 512, 2)[..., None]), 0, 255)
def barandilla():
    n = 256; a = np.zeros((n, n, 4), np.uint8); a[..., :3] = (38, 38, 40)
    for x in range(0, n, 32): a[:, x+13:x+19, 3] = 255
    a[:14, :, 3] = 255; a[232:244, :, 3] = 255; a[60:66, :, 3] = 255; return a
def lejos():
    """Un modulo de fachada (3,1 x 3,05 m) para la version de lejos: pared clara y ventana."""
    g = rgb(np.clip(.86+.02*nube(256, 256, 6), 0, 1)); v = np.asarray(Image.fromarray(huecos().astype(np.uint8)).crop((256, 0, 512, 512)).resize((100, 106), Image.BOX)); g[70:176, 78:178] = v; return g
# --- suelos
def asfalto(): n = 512; g = .27+.012*nube(n, n, 40)+.016*nube(n, n, 5)+.030*nube(n, n, .6); return rgb(np.clip(g, .1, .6), (1, 1.005, 1.02))
def losas(k, tono, junta, dado=False):
    n = 512; y, x = np.mgrid[0:n, 0:n]*k/n; f = np.floor(y).astype(int) % k; x = (x+.5*(f % 2)*dado) % k; c = np.floor(x).astype(int) % k; r = rng.normal(0, .025 if not dado else .05, (k, k))
    u, v = np.abs(x % 1-.5), np.abs(y % 1-.5); g = r[f, c]+.63+.018*nube(n, n, 1)+.03*nube(n, n, 30); g = np.where(np.maximum(u, v) > .5-junta, g*.72, g); return rgb(np.clip(g, 0, 1), tono)
def acera(): return losas(6, (.8, .77, .72), .022)
def adoquin(): return losas(16, (.98, .90, .80), .07, True)
def cesped(): n = 512; g = .36+.03*nube(n, n, 30)+.035*nube(n, n, 4)+.05*nube(n, n, .7); return rgb(np.clip(g, .1, .8), (.86, 1.06, .52))
def rio(): n = 512; g = .30+.02*nube(n, n, 40)+.02*nube(n, n, 9)+.012*nube(n, n, 2); return rgb(np.clip(g, .1, .6), (.80, 1.0, .82))
def roca():
    """Caliza de los Organos de Montoro: vetas y grietas verticales."""
    n = 1024; an = lambda a, b: (lambda q: q/q.std())(nd.gaussian_filter(rng.standard_normal((n, n)), (a, b), mode="wrap")); g = .62+.035*an(60, 14)+.035*an(40, 3)+.03*an(9, 1.6)+.022*an(2, 2)+.018*nube(n, n, .8)
    v = an(48, 2.2); g -= .20*np.clip(v-1.5, 0, 1); g -= .10*np.clip(an(3, 26)-1.9, 0, 1); return rgb(np.clip(g, .08, .95), (1., .965, .90))
if __name__ == "__main__":
    os.makedirs(D, exist_ok=True)
    materiales_scs()
    if "solo-mat" in __import__("sys").argv: raise SystemExit
    if "solo-roca" in sys.argv: dds("roca", roca()); mat("roca"); raise SystemExit
    sys.path[:0] = ["scripts/replica"]; from tiendas import lamina as rotulo
    f = rotulo; dds("rotulo", f()); mat("rotulo", spec=.1, brillo=30)
    if "solo-rotulos" in sys.argv: raise SystemExit
    for f in (enlucido, piedra, teja, huecos, barandilla, lejos, asfalto, acera, adoquin, cesped, rio, roca): dds(f.__name__, f())
    for n in ("enlucido", "piedra", "teja", "lejos", "acera", "adoquin", "cesped", "roca"): mat(n)
    # asfalto.mat va escrito a mano: es el asfalto de la N-232 del juego (Ruben, 2026-12-31)
    mat("rio", spec=.55, brillo=90); mat("huecos", spec=.25, brillo=60); mat("barandilla", "eut2.dif.spec.a.rfx", .1, 30)
