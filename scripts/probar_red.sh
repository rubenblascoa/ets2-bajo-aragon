#!/bin/bash
# Empaqueta lo montado, abre el juego aislado en un punto de la red, pulsa teclas y hace un montaje de las fotos.
# uso: probar_red.sh nombre de a fraccion "teclas"     (teclas: ver teclas.ps1)
source scripts/red.sh; B=C:/Users/Ruben/ets2-mcp/data/ba11juego; H="$B/Euro Truck Simulator 2"; ps="powershell -NoProfile -ExecutionPolicy Bypass -File"
P=$(tr -d '\r\n ' < $B/pid.txt); powershell -c "Get-Process -Id $P -EA SilentlyContinue | ? {\$_.Name -eq 'eurotrucks2'} | Stop-Process -Force"
[ -f salida/bajo_aragon/manifest.sii ] || { echo "el mod no esta entero: hay que generarlo antes"; exit 1; }
ba11 empaquetar salida/bajo_aragon salida/bajo_aragon.scs && cp salida/bajo_aragon.scs "$H/mod/bajo_aragon.scs" && python scripts/datos/punto.py $2 $3 $4 || exit 1
D=$B/fotos/$(date +%H%M%S)_$1; mkdir -p $D; $ps scripts/ver_juego.ps1 -Mapa europe -Max 60 > $B/salida.txt 2>&1 </dev/null; P=$(tr -d '\r\n ' < $B/pid.txt)
for i in $(seq 30); do grep -q "Sector force finished" "$H/game.log.txt" && break; sleep 1; done; sleep 9
if powershell -c "if(Get-Process -Id $P -EA SilentlyContinue){exit 0}else{exit 1}"; then $ps scripts/teclas.ps1 -Id $P -Prefijo $D/f_ -Teclas "$5"; else echo "EL JUEGO SE HA CERRADO"; fi
cp "$H/game.log.txt" $B/log_$1.txt; grep -aE "<ERROR>" $B/log_$1.txt | cut -c18-330 | sort | uniq -c | head -15
ls $D/f_*.png >/dev/null 2>&1 && python scripts/datos/hoja.py $D/f && cp $D/f.jpg $B/$1.jpg
