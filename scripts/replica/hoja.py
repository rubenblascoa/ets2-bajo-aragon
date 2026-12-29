"""Hoja de contactos de las vistas, para revisarlas de un vistazo. Uso: python scripts/replica/hoja.py vista ..."""
import sys; from PIL import Image
V = sys.argv[1:]; H = Image.new("RGB", (1920, 540*((len(V)+1)//2)))
for k, n in enumerate(V): H.paste(Image.open(f"salida/replica/{n}.png").resize((960, 540)), (k % 2*960, k//2*540))
H.save("salida/replica/_hoja.png")
