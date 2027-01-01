"""Prepara las fotos del README: recorta los paneles del juego y tapa el puntero del raton con el trozo de al lado. No retoca nada mas.
Uso: python scripts/datos/fotos_readme.py <carpeta de fotos del juego aislado>"""
import sys
from PIL import Image, ImageDraw, ImageFilter
F = {"castillo": "235445_hitos2/f06_1", "santa-maria": "235445_hitos2/f04_1", "cerro-del-castillo": "235445_hitos2/f05_1", "valle-del-guadalope": "235445_hitos2/f07_1",
     "lonja-y-ayuntamiento": "000847_cuesta/f02_1", "avenida": "000237_bloques/f05_1", "calle-en-cuesta": "000237_bloques/f06_1", "calle-en-curva": "000847_cuesta/f04_1",
     "noche": "221821_noche/f01_1", "senales": "224232_senales/f04_1", "ronda": "232054_vista9/f04_1", "desde-el-aire": "232054_vista9/f02_1"}
for n, f in F.items():
    im = Image.open(f"{sys.argv[1]}/{f}.png").convert("RGB"); x, y, a, b = 953, 533, 26, 34
    m = Image.new("L", (a, b), 0); ImageDraw.Draw(m).rectangle((3, 3, a-4, b-4), fill=255); im.paste(im.crop((x+a, y, x+2*a, y+b)), (x, y), m.filter(ImageFilter.GaussianBlur(1.5)))
    im.crop((0, 26, 1470, 853)).save(f"docs/fotos/{n}.jpg", quality=86, optimize=True)
