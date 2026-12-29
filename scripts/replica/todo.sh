#!/bin/bash
# Todas las vistas: primero lo comun, luego las vistas de tres en tres. Uso: bash scripts/replica/todo.sh [vista ...]
cd "$(dirname "$0")/../.."; python scripts/replica/escena.py ciudad & python scripts/replica/escena.py suelo & wait
V=("$@"); [ ${#V[@]} = 0 ] && V=(ciudad planta constitucion constitucion_aire toros casco glorieta andrade)
for k in 0 1 2; do L=(); for i in "${!V[@]}"; do [ $((i%3)) = $k ] && L+=("${V[$i]}"); done; [ ${#L[@]} -gt 0 ] && python scripts/replica/vistas.py "${L[@]}" & done; wait
