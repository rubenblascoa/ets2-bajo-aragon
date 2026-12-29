#!/bin/bash
# Abre el juego aislado con cada variante del mapa y dice si aguanta. uso: aguanta.sh carpeta_mod... (punto de salida ya puesto)
source scripts/net.sh; B=C:/Users/Ruben/ets2-mcp/data/ba11juego; H="$B/Euro Truck Simulator 2"; G="C:/Program Files (x86)/Steam/steamapps/common/Euro Truck Simulator 2"
for A in "$@"; do M=${A%%@*}   # carpeta@de,a,fraccion
  [ "$A" = "$M" ] || python scripts/datos/punto.py $(tr "," " " <<< "${A#*@}") || exit 1
  ba11 empaquetar $M $M.scs >/dev/null && cp $M.scs "$H/mod/bajo_aragon.scs"; t0=$(date +%s)
  P=$(powershell -NoProfile -c "\$env:SteamAppId='227300';\$env:SteamGameId='227300';(Start-Process '$G/bin/win_x64/eurotrucks2.exe' -WorkingDirectory '$G/bin/win_x64' -PassThru -ArgumentList '-nosingle','-preview','/map/europe.mbd','-previewconfig','/preview_config/1_run_normally.cfg','-homedir','$(cygpath -w "$B")','-noworkshop','-force_mods','-unlimitedlog','-nointro').Id" | tr -d '\r\n '); echo $P > $B/pid.txt
  r=aguanta; for i in $(seq 75); do sleep 1; tasklist //FI "PID eq $P" 2>/dev/null | grep -q eurotrucks2 || { r="SE CIERRA"; break; }
    [ $i -gt 5 ] && [ "$(grep -ac 'Sector force finished' "$H/game.log.txt")" -ge 2 ] && { n=$((n+1)); [ $n -ge 10 ] && break; }; done; n=0
  echo "$A: $r a los $(( $(date +%s)-t0 )) s; $(grep -a '<ERROR>' "$H/game.log.txt" | grep -v bre_tra1 | cut -c17-200 | sort | uniq -c | head -3)"
  powershell -NoProfile -c "Get-Process -Id $P -EA SilentlyContinue | ? {\$_.Name -eq 'eurotrucks2'} | Stop-Process -Force"; sleep 1
done
