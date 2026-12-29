#!/bin/bash
# Genera el mapa sin alguna parte y prueba si el juego aguanta. uso: variantes.sh "losetas,servicios" "losetas,aire" ...
source scripts/red.sh; compilar || exit 1; V=()
for v in "$@"; do d=salida/v_${v//,/_}; V+=($d); rm -rf $d; (BA11_SIN=$v ba11 generar "$JUEGO" data/ruta_escala.json salida/relieve.json salida/relieve.bin data/velocidades.json mod $d > $d.txt 2>&1 || touch $d.mal) & done; wait
for d in "${V[@]}"; do [ -f $d.mal ] && { echo "$d: no se genera"; grep -m1 -i unhandled $d.txt | cut -c1-200; rm $d.mal; exit 1; }; done
bash scripts/aguanta.sh "${V[@]}"
