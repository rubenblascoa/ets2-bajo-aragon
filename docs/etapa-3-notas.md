# Etapa 3: notas de trabajo

## Dos cierres del juego y su causa (2026-12-29)
Los dos salen al cruzar con carreteras el límite entre sectores de 4 km. El editor no los avisa. `validar` ahora los detecta.

1. **`Index outside array boundaries` al cargar el sector.** TruckLib guarda cada nodo solo en el sector donde cae. El juego busca los nodos de un elemento en el fichero de ese elemento. SCS repite el nodo en los dos ficheros. Corregido en `Insercion.RepartirNodos`.
2. **`ACCESS_VIOLATION` al acercarse a menos de unos 200 m del límite.** El `.desc` de cada sector guarda hasta dónde llega lo que contiene. SCS lo ensancha si algo se sale del cuadrado; nosotros copiábamos el original. Corregido en `Insercion.AmpliarLimites`.

Cómo se encontró: abriendo el juego en 15 puntos distintos y con partes del mapa quitadas (`scripts/aguanta.sh`, `scripts/variantes.sh`). Los puntos que fallaban estaban todos junto a z = 48000.

## Además
- Cada boca de cruce lleva un modelo de esquina (`corner0`, `corner1`... de la definición). El orden no cambia con el origen de la pieza.

## Muros invisibles en la calzada (2026-12-29)
- **Qué pasaba:** el camión se quedaba clavado en la carretera, con las ruedas patinando. En las fotos no se veía nada raro.
- **Causa:** TruckLib crea los terrenos con `Boundary = true`, que levanta un muro invisible en sus bordes. Las losetas de relieve pasan por debajo de la carretera y sus muros la cortaban. En 6 carreteras también estorbaba el muro lateral de otra.
- **Cómo se encontró:** misma salida y mismas teclas, quitando una cosa cada vez. Sin losetas, el camión llegaba a 66 km/h.
- **Arreglo:** `Muros.cs`. `validar` falla si vuelve a pasar y hay dos pruebas automáticas.
- **Lección:** mirar el mapa desde arriba no basta; hay que conducirlo. `scripts/rodar_todo.sh` entra en cada cruce por todos sus brazos.

## Abrir el juego en modo normal: no
Con el identificador de Steam, el juego carga el perfil real de Rubén desde la nube aunque se use `-homedir`. Pasó una vez, se cerró sin aceptar nada y se comprobó que ni la nube ni Documentos habían cambiado. Las pruebas automáticas van solo con `-preview`.
