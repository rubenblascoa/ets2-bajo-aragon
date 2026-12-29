#!/bin/bash
# Monta un mod aparte (salida/prueba_e) con la replica flotando sobre su sitio, para verla en el juego aislado. No toca salida/bajo_aragon. Uso: bash scripts/replica/prueba.sh
source scripts/red.sh; export MSYS_NO_PATHCONV=1
python - <<'P'
import json; c = json.load(open("salida/replica/colocacion.json"))+json.load(open("salida/replica/suelo.json"))
open("salida/replica/lista.txt", "w").write("\n".join(f"{q['t']};{-48834.53+q['x']:.3f};{q['y']-100:.3f};{48296.62+q['z']:.3f};{q['r']:.1f}" for q in c))
P
BA11_REPLICA=salida/replica/lista.txt ba11 generar "$JUEGO" data/ruta_escala.json salida/relieve.json salida/relieve.bin data/velocidades.json mod salida/prueba_e | grep -aE "replica|xcep|elementos" || exit 1
mkdir -p salida/m2/model; cp -r mod/model/ba11 salida/m2/model/          # las dos conversiones a la vez, cada una en su carpeta
ba11 modelos "$JUEGO" salida/replica/modelos.bin salida/prueba_e & A=$!; ba11 modelos "$JUEGO" salida/replica/suelo.bin salida/m2 | tail -1; wait $A || exit 1
cp salida/m2/model/ba11/als_* salida/prueba_e/model/ba11/ && cp salida/m2/def/world/model.ba11_suelo.sii salida/prueba_e/def/world/ || exit 1
ba11 empaquetar salida/prueba_e salida/prueba_e.scs
