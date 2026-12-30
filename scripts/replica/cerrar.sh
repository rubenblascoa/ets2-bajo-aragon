#!/bin/bash
# Cierra el juego de pruebas abierto por abrir.sh (solo ese proceso). Libera unos 4 GB antes de generar.
P=$(tr -d '\r\n ' < C:/Users/Ruben/ets2-mcp/data/ba11juego/pid.txt)
powershell -NoProfile -Command "\$p=Get-Process -Id $P -EA SilentlyContinue; if (\$p -and \$p.Name -eq 'eurotrucks2') { Stop-Process -Id $P -Force; Start-Sleep 3 }"
