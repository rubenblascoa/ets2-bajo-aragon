#!/bin/bash
# MotorLand, de los datos a salida/circuito. Despues hace falta scripts/red/red.py y relieve.py (los lanza .\ba11). Uso: bash scripts/circuito/cadena.sh
cd "$(dirname "$0")/../.."; mkdir -p salida/circuito
python scripts/circuito/suelo.py && { python scripts/circuito/usos_circuito.py & A=$!; python scripts/circuito/red_circuito.py && python scripts/circuito/edificios.py; B=$?; wait $A && [ $B = 0 ]; }
