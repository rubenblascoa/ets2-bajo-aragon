# Etapa 3: informe de cierre (v0.1, 2026-12-29)

## Estado de cada tarea
Los tres estados son: **compila**, **carga** (sin errores nuevos en `game.log.txt`, visto en el juego aislado por Claude) y **probado por Rubén**. Nada está todavía en el tercero.

| Tarea | Estado | Detalle |
|---|---|---|
| N-232, N-211 y unión con el mapa base | carga | 22,6 km de juego; 620 de 620 carreteras y piezas conectadas con Zaragoza |
| Cruces, rotondas y accesos | carga | 97 entradas recorridas con el camión, todas libres |
| Vías secundarias | carga | lista completa, con lo que falta y por qué: [carreteras.md](carreteras.md) |
| Finales limpios | carga | 12 cortes; probado uno |
| Relieve | carga | sin huecos en los 31 cruces, vistos desde arriba |
| Ciudad, empresa y gasolinera | carga | salen en el mapa y el GPS; la empresa muestra el icono de coger encargo |
| Límites de velocidad | carga | 1174 comprobaciones, 0 diferencias entre límite real, juego y señal |
| Radares y multas | carga | multa medida con un radar de prueba: [radares.md](radares.md) |
| Tráfico | carga | circulan coches y camiones |

## Lo que falta o no se ha podido comprobar
- **Una entrega completa.** El modo de pruebas no tiene mercado de trabajos y el modo normal abre la partida real de Rubén, así que no se usa.
- **Repostar** y conducir con remolque.
- La mayoría de los límites sale de la norma o de OSM, no de una señal vista. La columna "Fuente" de [velocidades.md](velocidades.md) lo dice en cada caso.
- Todas las carreteras tienen el mismo ancho; no hay edificios ni vegetación. Es lo previsto para la v0.1.

## Qué tiene que probar Rubén (unos 20 minutos)
1. Activar el mod 0.1.0 y entrar desde Zaragoza por la N-232.
2. Coger un encargo hacia Alcañiz, seguir el GPS y entregarlo en la almazara (Casa Olivera).
3. Sacar otro encargo de la almazara.
4. Repostar en la gasolinera de la N-232a.
5. Pasar deprisa por el radar de la N-232 al llegar al cruce con la N-211 viniendo de Zaragoza: tiene que multar.
6. Hacer captura de cualquier escalón, hueco o sitio donde el camión se pare.

## Para continuar esta etapa hizo falta
Dos cierres del juego y un fallo de muros invisibles, explicados en [etapa-3-notas.md](etapa-3-notas.md).
