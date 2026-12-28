"""Dibuja mod/icono.jpg (276 x 162, el tamano que usan los mods) con el trazado real de la N-232. Uso: python scripts/datos/icono.py"""
import json
from PIL import Image, ImageDraw, ImageFont
E = 4; W, H = 276 * E, 162 * E
n = json.load(open("data/ruta_escala.json"))["nodos"]
x0, x1 = min(p[0] for p in n), max(p[0] for p in n); z0, z1 = min(p[1] for p in n), max(p[1] for p in n)
k = min(W * .44 / (x1 - x0), H * .78 / (z1 - z0))
p = [(W * .53 + (x - x0) * k, H * .11 + (z - z0) * k) for x, z in n]
im = Image.new("RGB", (W, H), "#c9a26b"); d = ImageDraw.Draw(im)
d.polygon([(0, H), (0, H * .62), (W * .3, H * .5), (W * .62, H * .7), (W, H * .55), (W, H)], fill="#8f7a45")
d.line(p, fill="#3b3b3b", width=9 * E, joint="curve"); d.line(p, fill="#f4f1e6", width=1 * E, joint="curve")
for q, c in ((p[0], "#f4f1e6"), (p[-1], "#a8322a")): d.ellipse([q[0] - 7 * E, q[1] - 7 * E, q[0] + 7 * E, q[1] + 7 * E], fill=c, outline="#3b3b3b", width=2 * E)
f = lambda t: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", t * E)
d.text((12 * E, 12 * E), "Bajo\nAragón", font=f(30), fill="#2d2417", spacing=2 * E); d.text((12 * E, 136 * E), "N-232 · en desarrollo", font=f(11), fill="#f4f1e6")
im.resize((276, 162), Image.LANCZOS).save("mod/icono.jpg", quality=92)
