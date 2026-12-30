#!/bin/bash
# Monta el mod completo, con la ciudad real en su sitio, en salida/prueba_e (o en BA11_DESTINO, que es como lo llama .\ba11) y lo empaqueta. Uso: bash scripts/replica/prueba.sh
D=${BA11_DESTINO:-salida/prueba_e}; source scripts/red.sh; export MSYS_NO_PATHCONV=1
BA11_CIUDAD=salida/replica ba11 generar "$JUEGO" data/ruta_escala.json salida/relieve.json salida/relieve.bin data/velocidades.json mod $D > salida/replica/generar.log 2>&1; r=$?; grep -aE "ciudad:|xcep|   at |elementos" salida/replica/generar.log; [ $r = 0 ] || exit 1
mkdir -p salida/m2/model; cp -r mod/model/ba11 salida/m2/model/          # las conversiones a la vez, cada una en su carpeta
ba11 modelos "$JUEGO" salida/replica/modelos.bin $D & A=$!; ba11 modelos "$JUEGO" salida/replica/suelo.bin salida/m2 | tail -1; wait $A || exit 1
cp salida/m2/model/ba11/als_* $D/model/ba11/ && cp salida/m2/def/world/model.ba11_suelo.sii $D/def/world/ || exit 1
rm -f $D/model/ba11/*.pmc; cp salida/replica/choque/*.pmc $D/model/ba11/ || exit 1
ba11 ciudadreal "$JUEGO" salida/replica $D || exit 1
ba11 empaquetar $D $D.scs
