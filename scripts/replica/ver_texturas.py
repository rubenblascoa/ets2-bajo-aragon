"""Hoja con las texturas sacadas a salida/tex, para elegir. Fondo rosa = transparente. Uso: python scripts/replica/ver_texturas.py"""
import glob, io, os; from PIL import Image, ImageDraw
F = sorted(glob.glob("salida/tex/*.dds")); H = Image.new("RGB", (1600, 410*((len(F)+3)//4)), "#444")
for k, f in enumerate(F):
    d = bytearray(open(f, "rb").read())
    if d[84:88] == b"DX10": d[84:88] = {71: b"DXT1", 72: b"DXT1", 77: b"DXT5", 78: b"DXT5"}.get(d[128], b"DX10"); d = d[:128]+d[148:]       # cabecera antigua, la que PIL abre
    try: i = Image.open(io.BytesIO(d)); s = i.size; i = i.convert("RGBA"); i = Image.alpha_composite(Image.new("RGBA", s, (255, 0, 255, 255)), i).convert("RGB").resize((395, 380))
    except Exception as e: print(f, e); continue
    H.paste(i, (k % 4*400, k//4*410+25)); ImageDraw.Draw(H).text((k % 4*400+4, k//4*410+6), f"{os.path.basename(f)} {s}", fill="white")
H.save("salida/tex/_hoja.png"); print(len(F))
