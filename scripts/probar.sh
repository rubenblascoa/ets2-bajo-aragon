#!/bin/bash
# Arranca el juego en Europa completa en un punto, pulsa teclas y hace un montaje. uso: probar.sh nombre x y z rumbo "teclas"
B=C:/Users/Ruben/ets2-mcp/data/ba11juego; H="$B/Euro Truck Simulator 2"; ps="powershell -NoProfile -ExecutionPolicy Bypass -File"
P=$(tr -d '\r\n ' < $B/pid.txt); powershell -c "Get-Process -Id $P -EA SilentlyContinue | ? {\$_.Name -eq 'eurotrucks2'} | Stop-Process -Force"; sleep 2
python herramientas/salida_europa.py C:/Users/Ruben/ets2-mcp/data/europe901/base/map/europe.mbd "$H/mod/user_map/map/europe.mbd" $2 $3 $4 $5
$ps herramientas/ver_juego.ps1 -Mapa europe -Max 90 > $B/salida.txt 2>&1 </dev/null; sed -n 1p $B/salida.txt
P=$(tr -d '\r\n ' < $B/pid.txt); sleep 4; $ps herramientas/teclas.ps1 -Id $P -Prefijo $B/$1_ -Teclas "$6"
cp "$H/game.log.txt" $B/log_$1.txt; grep -E "<ERROR>" $B/log_$1.txt; stat -c 'ultimo cuelgue %y' "$H/game.crash.txt"
n=$(grep -o FOTO <<< "$6" | wc -l); python herramientas/montaje.py $B/$1.png $(seq -f "$B/$1_%g.png" 1 $n)
