"""Junta en una imagen el GPS y el cuadro de varias capturas. uso: montaje.py salida.png foto1.png ..."""
import sys
from PIL import Image
f=sys.argv[2:];o=Image.new("RGB",(450*len(f),540))
for i,n in enumerate(f):
    m=Image.open(n).convert("RGB");o.paste(m.crop((1460,690,1910,970)),(450*i,0));o.paste(m.resize((450,253)),(450*i,284))
o.save(sys.argv[1])
