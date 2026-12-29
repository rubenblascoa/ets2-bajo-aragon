#!/bin/bash
# Monta un mod aparte (salida/prueba_e) con la ciudad real en alto sobre su sitio, para probarla en el juego aislado. No toca salida/bajo_aragon. Uso: bash scripts/replica/prueba.sh
source scripts/red.sh; export MSYS_NO_PATHCONV=1
BA11_CIUDAD=salida/replica ba11 generar "$JUEGO" data/ruta_escala.json salida/relieve.json salida/relieve.bin data/velocidades.json mod salida/prueba_e > salida/replica/generar.log 2>&1; r=$?; grep -aE "ciudad:|xcep|   at |elementos" salida/replica/generar.log; [ $r = 0 ] || exit 1
mkdir -p salida/m2/model; cp -r mod/model/ba11 salida/m2/model/          # las conversiones a la vez, cada una en su carpeta
ba11 modelos "$JUEGO" salida/replica/modelos.bin salida/prueba_e & A=$!; ba11 modelos "$JUEGO" salida/replica/suelo.bin salida/m2 | tail -1; wait $A || exit 1
cp salida/m2/model/ba11/als_* salida/prueba_e/model/ba11/ && cp salida/m2/def/world/model.ba11_suelo.sii salida/prueba_e/def/world/ || exit 1
rm -f salida/prueba_e/model/ba11/*.pmc; cp salida/replica/choque/*.pmc salida/prueba_e/model/ba11/ || exit 1
ba11 ciudadreal "$JUEGO" salida/replica salida/prueba_e || exit 1
ba11 empaquetar salida/prueba_e salida/prueba_e.scs
