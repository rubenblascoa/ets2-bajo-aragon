# Etapa 3: notas de trabajo

## Dos cierres del juego y su causa (2026-12-29)
Los dos salen al cruzar con carreteras el límite entre sectores de 4 km. El editor no los avisa. `validar` ahora los detecta.

1. **`Index outside array boundaries` al cargar el sector.** TruckLib guarda cada nodo solo en el sector donde cae. El juego busca los nodos de un elemento en el fichero de ese elemento. SCS repite el nodo en los dos ficheros. Corregido en `Insercion.RepartirNodos`.
2. **`ACCESS_VIOLATION` al acercarse a menos de unos 200 m del límite.** El `.desc` de cada sector guarda hasta dónde llega lo que contiene. SCS lo ensancha si algo se sale del cuadrado; nosotros copiábamos el original. Corregido en `Insercion.AmpliarLimites`.

Cómo se encontró: abriendo el juego en 15 puntos distintos y con partes del mapa quitadas (`scripts/aguanta.sh`, `scripts/variantes.sh`). Los puntos que fallaban estaban todos junto a z = 48000.

## Además
- Cada boca de cruce lleva un modelo de esquina (`corner0`, `corner1`... de la definición). El orden no cambia con el origen de la pieza.
