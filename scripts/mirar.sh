#!/bin/bash
# Fotografia puntos con el juego aislado abierto, comprobando en el registro que cada orden ha entrado. Uso: mirar.sh lista nombre   (lista: x;y;z;giro;cabeceo por linea)
B=C:/Users/Ruben/ets2-mcp/data/ba11juego; G="$B/Euro Truck Simulator 2/game.log.txt"; P=$(tr -d '\r\n ' < $B/pid.txt); [ "$(powershell -NoProfile -Command "(Get-Process -Id $P -EA SilentlyContinue).ProcessName" | tr -d '\r\n ')" = eurotrucks2 ] || { echo "el juego aislado no esta abierto: no toco nada"; exit 1; }
D=$B/fotos/$(date +%H%M%S)_$2; mkdir -p $D; k=0
teclas(){ powershell -NoProfile -ExecutionPolicy Bypass -File scripts/teclas.ps1 -Id $P -Prefijo $D/$2 -Teclas "$1" </dev/null >/dev/null; }
orden(){ local n; for i in 1 2 3; do n=$(grep -acF "$1" "$G"); teclas "T=$(echo "$1" | sed 's/_/~/g; s/ /_/g') ENTER:80 -:700" x; [ $(grep -acF "$1" "$G") -gt $n ] && return 0; teclas "CONSOLA:100 -:700" x; done; echo "la orden no entra: $1" >&2; return 1; }
teclas "N0:100 -:300" x
[ -n "$LIMPIO" ] && { orden "g_show_game_elements 0"; orden "g_fps 0"; }      # LIMPIO=1: sin paneles
[ -n "$HORA" ] && orden "g_set_time $HORA 0"      # HORA=22: de noche
while IFS= read -r l; do [ -z "$l" ] && continue; k=$((k+1)); orden "goto $l" && teclas "-:3500 FOTO" "$(printf 'f%02d_' $k)"; done < <(tr -d '\r' < $1; echo)
ls $D/f*.png | wc -l; python - $D <<'P'
import glob,sys
from PIL import Image
F=sorted(glob.glob(sys.argv[1]+'/f*.png')); H=Image.new('RGB',(1920,540*((len(F)+1)//2)))
for i,f in enumerate(F): H.paste(Image.open(f).convert('RGB').resize((960,540)),(i%2*960,i//2*540))
H.save('C:/Users/Ruben/ets2-mcp/data/ba11juego/mirar.jpg')
P
