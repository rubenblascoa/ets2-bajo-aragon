# Velocidades de la v0.1

Lo escribe `scripts/red/velocidad.py`; no se edita a mano. `ba11 limites` lee el mapa ya generado y comprueba que límite real, límite del juego y señal son iguales en cada carretera y sentido.

- **Orden de las fuentes:** señal vista en vídeo, OpenStreetMap (© colaboradores de OpenStreetMap, ODbL), norma general.
- **Norma:** Reglamento General de Circulación, art. 48 (convencional: 90 coches, 80 camiones) y art. 50 (travesía 50, calle de un carril por sentido 30).
- **Coche y camión:** el juego ya limita a 80 los camiones en España. Donde el límite es menor de 90, el mapa lleva un área de velocidad que vale para todos: jugador, GPS y tráfico.
- **Sin confirmar en la zona:** todo lo que no sale de una señal vista.

| Vía | Límite real | Coche en el juego | Camión en el juego | Sentido | Metros de juego | Fuente |
|---|---|---|---|---|---|---|
| A-1408 | 90 | 90 | 80 | ambos | 964 | norma: carretera convencional (RGC art. 48) |
| A-1409 | 90 | 90 | 80 | ambos | 584 | norma: carretera convencional (RGC art. 48) |
| A-1409 | 50 | 50 | 50 | ambos | 739 | OSM |
| A-1410 | 90 | 90 | 80 | ambos | 1036 | norma: carretera convencional (RGC art. 48) |
| A-1415 | 90 | 90 | 80 | ambos | 504 | norma: carretera convencional (RGC art. 48) |
| A-2405 | 90 | 90 | 80 | ambos | 842 | norma: carretera convencional (RGC art. 48) |
| A-2407 | 90 | 90 | 80 | ambos | 450 | OSM |
| A-2407 | 90 | 90 | 80 | ambos | 52 | norma: carretera convencional (RGC art. 48) |
| Avenida Aragón | 30 | 30 | 30 | ambos | 199 | norma: calle de un carril por sentido (RGC art. 50) |
| Avenida Aragón | 30 | 30 | 30 | ambos | 218 | OSM |
| Avenida Galán Bergua | 30 | 30 | 30 | ambos | 113 | norma: calle de un carril por sentido (RGC art. 50) |
| Camino de la Vía | 30 | 30 | 30 | ambos | 580 | OSM |
| N-211 | 90 | 90 | 80 | ambos | 1301 | norma: carretera convencional (RGC art. 48) |
| N-211 | 90 | 90 | 80 | ambos | 2228 | OSM |
| N-211 | 90 | 90 | 80 | ambos | 455 | OSM; OSM dice 100, pero desde 2019 el maximo sin separacion fisica es 90 |
| N-211a | 50 | 50 | 50 | ambos | 1113 | OSM |
| N-211a | 50 | 50 | 50 | ambos | 113 | travesía sin señal localizada: 50 (RGC art. 50) |
| N-232 | 90 | 90 | 80 | ambos | 2441 | OSM |
| N-232 | 90 | 90 | 80 | ambos | 1646 | norma: carretera convencional (RGC art. 48) |
| N-232 | 80 | 80 | 80 | ambos | 374 | OSM |
| N-232 | 70 | 70 | 70 | vuelta | 191 | señales R-301 vistas en vídeo aLLAy9NP_SM (70 en el km 131,18 y 90 en el 131,97), sitio aproximado |
| N-232 | 50 | 50 | 50 | ambos | 75 | OSM |
| N-232a | 90 | 90 | 80 | ambos | 430 | norma: carretera convencional (RGC art. 48) |
| N-232a | 50 | 50 | 50 | ambos | 280 | OSM |
| N-232a | 50 | 50 | 50 | ambos | 720 | travesía sin señal localizada: 50 (RGC art. 50) |
| N-420 | 90 | 90 | 80 | ambos | 187 | OSM |
| Ronda Belchite | 30 | 30 | 30 | ambos | 243 | norma: calle de un carril por sentido (RGC art. 50) |
| TE-35 | 90 | 90 | 80 | ambos | 708 | norma: carretera convencional (RGC art. 48) |
| TE-V-1336 | 90 | 90 | 80 | ambos | 946 | norma: carretera convencional (RGC art. 48) |
| TE-V-7032 | 90 | 90 | 80 | ambos | 1266 | norma: carretera convencional (RGC art. 48) |
| TE-V-7032 | 50 | 50 | 50 | ambos | 500 | OSM |
| TE-V-7033 | 90 | 90 | 80 | ambos | 441 | norma: carretera convencional (RGC art. 48) |
| calle | 30 | 30 | 30 | ambos | 230 | norma: calle de un carril por sentido (RGC art. 50) |
| enlace | 90 | 90 | 80 | ambos | 49 | norma: carretera convencional (RGC art. 48) |
