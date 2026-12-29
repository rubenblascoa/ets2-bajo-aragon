# Calcula la red y el relieve, compila y genera el mod en salida/bajo_aragon. Se para en el primer fallo. Uso: source scripts/red.sh; todo
source scripts/net.sh
JUEGO="C:/Program Files (x86)/Steam/steamapps/common/Euro Truck Simulator 2"
reciente(){ local s=$1; shift; [ -s "$s" ] || return 1; for f in "$@"; do [ "$f" -nt "$s" ] && return 1; done; }   # la salida es posterior a todo lo que la produce
red(){ reciente data/red.json scripts/red/red.py scripts/red/grafo.py scripts/datos/tramos_geo.py || python scripts/red/red.py > salida/red.txt; }
relieve(){ reciente data/tramo_vestido.json data/red.json scripts/tramo/vestir.py data/fachadas_tramo.json scripts/tramo/casco.py scripts/tramo/modelos.py || { python scripts/tramo/vestir.py > salida/vestir.txt && python scripts/tramo/casco.py > salida/casco.txt; }; reciente salida/relieve.bin data/tramo_vestido.json scripts/red/usos.py data/red.json scripts/red/relieve.py salida/scs.json || python scripts/red/relieve.py > salida/relieve.txt; }
velocidad(){ reciente data/velocidades.json salida/relieve.json scripts/red/velocidad.py data/velocidades_senal.csv || python scripts/red/velocidad.py > salida/velocidad.txt; }
generar(){ reciente data/carteles.json data/red.json data/destinos.csv scripts/red/carteles.py || python scripts/red/carteles.py > salida/carteles_red.txt;  ba11 generar "$JUEGO" data/ruta_escala.json salida/relieve.json salida/relieve.bin data/velocidades.json mod salida/bajo_aragon; }
todo(){ { compilar & a=$!; { red && relieve && velocidad; } & b=$!; wait $a && wait $b; } && generar && ba11 validar "$JUEGO" salida/bajo_aragon; }
