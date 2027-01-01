#!/bin/bash
# Pone el camion en cada punto de servicio y mira si el juego lo ofrece; en el ultimo pulsa Intro. Nunca Escape: abre el menu principal y tapa lo demas. Con el juego aislado abierto.
# MOTOR=1 apaga (o enciende) el motor antes de la foto.
# Uso: servir.sh nombre "x;y;z;giro" ...   (fotos en salida/caps/<nombre>.jpg)
B=C:/Users/Ruben/ets2-mcp/data/ba11juego; G="$B/Euro Truck Simulator 2/game.log.txt"; P=$(tr -d '\r\n ' < $B/pid.txt); N=$1; shift; D=$B/fotos/$N; mkdir -p $D; rm -f $D/*.png; i=0
teclas(){ powershell -NoProfile -ExecutionPolicy Bypass -File scripts/teclas.ps1 -Id $P -Prefijo "$D/$2" -Teclas "$1" </dev/null >/dev/null; }
cuenta(){ grep -ac "$1" "$G"; }
for p in "$@"; do i=$((i+1)); ok=0
  for r in 1 2 3; do a=$(cuenta "Teleported from"); g=$(cuenta "goto $p"); teclas "N0:100 -:300 CONSOLA:100 -:500 T=goto_$p;0 ENTER:80 -:400" x; [ $(cuenta "goto $p") -gt $g ] || continue
    teclas "CONSOLA:100 -:1800 CTRLF9 -:1200" x; [ $(cuenta "Teleported from") -gt $a ] && { ok=1; break; }; done
  [ $ok = 1 ] || { echo "$i: no entra"; continue; }
  t="N1:100 -:1500 ${MOTOR:+E:150 -:2500 }FOTO"; [ $i = $# ] && t="$t ENTER:100 -:3500 FOTO"; teclas "$t" "$(printf '%02d_' $i)"; done
python - $D salida/caps/$N.jpg <<'P'
import glob,sys
from PIL import Image
F=sorted(glob.glob(sys.argv[1]+'/*.png')); H=Image.new('RGB',(1920,540*((len(F)+1)//2)))
for i,f in enumerate(F): H.paste(Image.open(f).convert('RGB').resize((960,540)),(i%2*960,i//2*540))
H.save(sys.argv[2],quality=80); print(H.size)
P
