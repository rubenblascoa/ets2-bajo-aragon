#!/bin/bash
# Fotos desde puntos fijos con el juego aislado abierto. Uso: camaras.sh nombre "x;y;z;giro;cabeceo" ...
B=C:/Users/Ruben/ets2-mcp/data/ba11juego; P=$(tr -d '\r\n ' < $B/pid.txt); N=$1; shift; D=$B/fotos/$(date +%H%M%S)_$N; mkdir -p $D
K=""; for c in "$@"; do K="$K T=goto_${c} ENTER:80 -:${ESPERA:-3500} FOTO"; done
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/teclas.ps1 -Id $P -Prefijo $D/f_ -Teclas "N0:100 -:400 CONSOLA:100 -:600 $K CONSOLA:100" | tail -1
python - $D salida/$N.jpg <<'PY'
import sys,glob,re
from PIL import Image
F=sorted(glob.glob(sys.argv[1]+"/f_*.png"),key=lambda f:int(re.findall(r"f_(\d+)",f)[0])); c=2; O=Image.new("RGB",(1920,540*((len(F)+1)//2)))
for i,f in enumerate(F): O.paste(Image.open(f).convert("RGB").resize((960,540)),((i%2)*960,i//2*540))
O.save(sys.argv[2],quality=88)
PY
