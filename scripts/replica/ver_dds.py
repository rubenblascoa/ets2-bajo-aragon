"""Hoja con las texturas del juego sacadas con `ba11 texturas` (solo para mirarlas; no van a git). Uso: python scripts/replica/ver_dds.py <carpeta> <salida.jpg> [columnas]"""
import glob, io, struct, sys
from PIL import Image, ImageDraw
def abre(f):
    b = open(f, "rb").read()
    if b[84:88] == b"DX10" and struct.unpack_from("<I", b, 128)[0] in (71, 72, 74, 75, 77, 78):      # PIL no lee BC1-3 con cabecera DX10: se pasa a la antigua
        n = {71: b"DXT1", 72: b"DXT1", 74: b"DXT3", 75: b"DXT3", 77: b"DXT5", 78: b"DXT5"}[struct.unpack_from("<I", b, 128)[0]]; b = b[:84]+n+b[88:128]+b[148:]
    return Image.open(io.BytesIO(b)).convert("RGBA")
if __name__ == "__main__":
    F = sorted(glob.glob(sys.argv[1]+"/*.dds")); k = int(sys.argv[3]) if len(sys.argv) > 3 else 5; H = Image.new("RGB", (k*330, ((len(F)+k-1)//k)*350), "#a0a"); d = ImageDraw.Draw(H)
    for i, f in enumerate(F):
        im = abre(f); x, y = i % k*330, i//k*350; H.paste(im.convert("RGB").resize((320, 320)), (x, y+20)); d.text((x, y+4), f"{f.replace(chr(92), '/').split('/')[-1][:-4]} {im.size} a{im.getchannel('A').getextrema()}", fill="white")
    H.save(sys.argv[2], quality=88); print(len(F), H.size)
