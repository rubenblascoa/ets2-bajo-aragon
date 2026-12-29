#!/bin/bash
# Pulsa teclas o clics en el juego aislado ya abierto y deja la ultima tanda de fotos en ba11juego/<nombre>.jpg. Uso: pulsa.sh nombre "teclas"
B=C:/Users/Ruben/ets2-mcp/data/ba11juego; P=$(tr -d '\r\n ' < $B/pid.txt); D=$B/fotos/$(date +%H%M%S)_$1; mkdir -p $D
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/teclas.ps1 -Id $P -Prefijo $D/f_ -Teclas "$2" | tail -2; python scripts/datos/hoja.py $D/f; cp $D/f.jpg $B/$1.jpg
