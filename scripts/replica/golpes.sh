#!/bin/bash
# Pone el camion delante de cada punto, acelera y mide donde se para, con el juego aislado abierto. Uso: golpes.sh nombre "x;y;z;giro" ...   (fotos en salida/caps/<nombre>.jpg)
B=C:/Users/Ruben/ets2-mcp/data/ba11juego; G="$B/Euro Truck Simulator 2/game.log.txt"; P=$(tr -d '\r\n ' < $B/pid.txt); N=$1; shift; D=$B/fotos/$N; mkdir -p $D; rm -f $D/*.png; i=0
teclas(){ powershell -NoProfile -ExecutionPolicy Bypass -File scripts/teclas.ps1 -Id $P -Prefijo "$D/$2" -Teclas "$1" </dev/null >/dev/null; }
cuenta(){ grep -ac "$1" "$G"; }
for p in "$@"; do i=$((i+1)); ok=0
  for r in 1 2 3; do a=$(cuenta "Teleported from"); g=$(cuenta "goto $p")
    teclas "N0:100 -:300 CONSOLA:100 -:500 T=goto_$p;0 ENTER:80 -:400" x
    [ $(cuenta "goto $p") -gt $g ] || continue                      # la consola estaba abierta: la pulsacion la ha cerrado; otra vez
    teclas "CONSOLA:100 -:2200 CTRLF9 -:1500" x; [ $(cuenta "Teleported from") -gt $a ] && { ok=1; break; }; done
  [ $ok = 1 ] || { echo "$i: no entra"; continue; }
  teclas "N1:100 -:900 FOTO W:${SEG:-6000} FOTO W:2500 FOTO S:800" "$(printf '%02d_' $i)"; done
python - $D salida/caps/$N.jpg <<'P'
import glob,sys
from PIL import Image
F=sorted(glob.glob(sys.argv[1]+'/*.png')); H=Image.new('RGB',(1920,360*((len(F)+2)//3)))
for i,f in enumerate(F): H.paste(Image.open(f).convert('RGB').resize((640,360)),(i%3*640,i//3*360))
H.save(sys.argv[2],quality=80); print(H.size)
P
grep -a "Teleported" "$G" | tail -$i | cut -c18-140
