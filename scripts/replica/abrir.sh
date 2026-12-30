#!/bin/bash
# Abre el juego aislado con salida/prueba_e.scs (solo si nadie usa el PC) y guarda su registro. Uso: bash scripts/replica/abrir.sh nombre [segundos sin tocar el PC]
source scripts/red.sh; B=C:/Users/Ruben/ets2-mcp/data/ba11juego; H="$B/Euro Truck Simulator 2"
powershell -NoProfile -Command 'if (Get-Process eurotrucks2 -EA SilentlyContinue) { exit 1 }' || { echo "hay un juego abierto: no abro otro"; exit 1; }
s=$(powershell -NoProfile -File scripts/parado.ps1 | tr -d '\r'); [ "$s" -ge "${2:-180}" ] || { echo "PC en uso (parado $s s): no abro"; exit 1; }
cp "${BA11_MOD:-salida/prueba_e.scs}" "$H/mod/bajo_aragon.scs" && python scripts/datos/punto.py acceso_oeste s_zaragoza .5 || exit 1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/ver_juego.ps1 -Mapa europe -Max 60 > $B/salida.txt 2>&1 </dev/null
echo "esperando a que cargue del todo"; for i in $(seq 30); do grep -q "Sector force finished" "$H/game.log.txt" && break; sleep 1; done
ID=$(tr -d "\r\n " < $B/pid.txt); n=0; for i in $(seq 25); do r=$(powershell -NoProfile -Command "\$p=Get-Process -Id $ID -EA SilentlyContinue; if (!\$p) {'cerrado'} else {\$c=\$p.CPU; sleep 2; \$p.Refresh(); \$p.Responding}" | tr -d "\r"); [ "$r" = True ] && n=$((n+1)) || n=0; [ "$r" = cerrado ] && { echo "EL JUEGO SE HA CERRADO"; break; }; [ $n -ge 4 ] && break; done; [ $n -ge 4 ] || echo "NO RESPONDE: posible cuelgue"
cp "$H/game.log.txt" $B/log_$1.txt
echo "abierto; errores:"; grep -aE "<ERROR>|<WARNING>.*(ba11|alc_)" $B/log_$1.txt | cut -c18-260 | sort | uniq -c | head -25
