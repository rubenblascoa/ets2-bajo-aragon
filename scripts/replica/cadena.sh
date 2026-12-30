#!/bin/bash
# Genera la ciudad y su union con las afueras, desde los datos hasta salida/prueba_e.scs, y la comprueba. Lo pesado va de uno en uno (suave.py). Uso: bash scripts/replica/cadena.sh
cd "$(dirname "$0")/../.."; S="python scripts/suave.py python"; L=salida/cadena; mkdir -p $L
p() { local n=$1; shift; "$@" > $L/$n.log 2>&1 || { echo "FALLA $n: $(tail -3 $L/$n.log | cut -c1-400)"; return 1; }; }
p nivelar $S scripts/replica/nivelar.py && p red_ciudad $S scripts/replica/red_ciudad.py 1300 && p gasolineras python scripts/replica/gasolineras.py && p servicios python scripts/replica/servicios.py || exit 1
(p suelo $S scripts/replica/suelo_real.py 0 0 1330 && p arboles $S scripts/replica/arboles.py 1300 && p mobiliario $S scripts/replica/mobiliario.py) & A=$!
(p fabrica $S scripts/replica/fabrica.py 0 0 1330 && p choque $S scripts/replica/choque.py) & B=$!
(p red $S scripts/red/red.py && p usos $S scripts/replica/suelos_uso.py && p relieve $S scripts/red/relieve.py && p velocidad python scripts/red/velocidad.py && p carteles python scripts/red/carteles.py && p rotulos python scripts/red/rotulos.py) & C=$!
r=0; for x in $A $B $C; do wait $x || r=1; done; [ $r = 0 ] || exit 1
bash scripts/replica/rehacer.sh sin-relieve
