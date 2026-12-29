#!/bin/bash
# Mide FPS (media y 1 % bajo) y memoria de video en cada punto de una lista, con el juego aislado abierto. Uso: fps.sh lista salida.csv [segundos]
# La consola se abre y se cierra con la misma tecla: cada orden se comprueba en game.log.txt, y si no ha entrado no se mide.
source scripts/net.sh; B=C:/Users/Ruben/ets2-mcp/data/ba11juego; G="$B/Euro Truck Simulator 2/game.log.txt"; P=$(tr -d '\r\n ' < $B/pid.txt)
teclas(){ powershell -NoProfile -ExecutionPolicy Bypass -File scripts/teclas.ps1 -Id $P -Prefijo $FOTOS/f_ -Teclas "$1" </dev/null >/dev/null; }
van(){ grep -aF "$1" "$G" | grep -avc "unknown command"; }      # una orden mal escrita tambien sale en el registro: no cuenta
orden(){ local n; for i in 1 2 3; do n=$(van "$1"); teclas "T=$(echo "$1" | sed 's/_/~/g; s/ /_/g') ENTER:80 -:900"; [ $(van "$1") -gt $n ] && return 0; teclas "CONSOLA:100 -:700"; done; echo "la orden no entra: $1" >&2; return 1; }
FOTOS=$B/fotos/$(date +%H%M%S)_fps; mkdir -p $FOTOS; teclas "N0:100 -:300"
grep -q '^uset r_vsync "0"' "$B/Euro Truck Simulator 2/config.cfg" || echo "OJO: el juego ha arrancado con sincronizacion vertical; r_vsync 0 en marcha no la quita y el resultado se queda en 60 o 30" >&2
orden "g_set_time 12 0" || exit 1; for o in ${ESCALA:+"r_scale_x ${ESCALA%x*}" "r_scale_y ${ESCALA#*x}"}; do orden "$o" || exit 1; done      # ESCALA=1.5x2
echo "sitio;fps;fps_1_bajo;fotogramas;saltos;vram_mb" > $2; k=0
while IFS= read -r l; do
  [ -z "$l" ] && continue; orden "goto ${l#*;}" || exit 1; sleep 7; r=$(ba11 fps ${3:-8} "${l%%;*}" </dev/null)
  echo "$r;$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)" | tee -a $2; k=$((k+1)); powershell -NoProfile -ExecutionPolicy Bypass -File scripts/teclas.ps1 -Id $P -Prefijo $FOTOS/p${k}_ -Teclas "FOTO" </dev/null >/dev/null
done < <(tr -d '\r' < $1; echo)
teclas "CONSOLA:100"; echo "fotos en $FOTOS"
