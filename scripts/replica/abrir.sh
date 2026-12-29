#!/bin/bash
# Abre el juego aislado con salida/prueba_e.scs (solo si nadie usa el PC) y guarda su registro. Uso: bash scripts/replica/abrir.sh nombre [segundos sin tocar el PC]
source scripts/red.sh; B=C:/Users/Ruben/ets2-mcp/data/ba11juego; H="$B/Euro Truck Simulator 2"
powershell -NoProfile -Command 'if (Get-Process eurotrucks2 -EA SilentlyContinue) { exit 1 }' || { echo "hay un juego abierto: no abro otro"; exit 1; }
s=$(powershell -NoProfile -File scripts/parado.ps1 | tr -d '\r'); [ "$s" -ge "${2:-180}" ] || { echo "PC en uso (parado $s s): no abro"; exit 1; }
cp salida/prueba_e.scs "$H/mod/bajo_aragon.scs" && python scripts/datos/punto.py poligono_norte gasolinera .5 || exit 1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/ver_juego.ps1 -Mapa europe -Max 60 > $B/salida.txt 2>&1 </dev/null
for i in $(seq 30); do grep -q "Sector force finished" "$H/game.log.txt" && break; sleep 1; done; cp "$H/game.log.txt" $B/log_$1.txt
echo "abierto; errores:"; grep -aE "<ERROR>|<WARNING>.*(ba11|alc_)" $B/log_$1.txt | cut -c18-260 | sort | uniq -c | head -25
