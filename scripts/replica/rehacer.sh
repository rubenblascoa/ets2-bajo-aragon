#!/bin/bash
# Relieve de fuera, mod de prueba con la ciudad y comprobaciones a la vez. Uso: bash scripts/replica/rehacer.sh [sin-relieve]
if [ "$1" != sin-relieve ]; then python scripts/red/relieve.py > salida/relieve.log 2>&1 || { tail -5 salida/relieve.log; exit 1; }; fi
bash scripts/replica/prueba.sh > salida/prueba.log 2>&1 & A=$!
for s in red/solapes red/huecos red/matorral red/fondo replica/estorbos; do (python scripts/$s.py > salida/${s#*/}.log 2>&1; r=$?; echo "== $s $r: $(tail -1 salida/${s#*/}.log | cut -c1-300)") & done
wait $A; R=$?; wait; tail -8 salida/prueba.log | cut -c1-250; grep -a "limites\|salidas\|se llega\|trozos de red" salida/replica/generar.log | cut -c1-300; echo "FIN $R"; exit $R
