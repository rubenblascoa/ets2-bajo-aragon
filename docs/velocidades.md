# Velocidades de la v0.1

Lo escribe `scripts/red/velocidad.py`; no se edita a mano. `ba11 limites` lee el mapa ya generado y comprueba que límite real, límite del juego y señal son iguales en cada carretera y sentido.

- **Orden de las fuentes:** señal vista en vídeo, OpenStreetMap (© colaboradores de OpenStreetMap, ODbL), norma general.
- **Norma:** Reglamento General de Circulación, art. 48 (convencional: 90 coches, 80 camiones) y art. 50 (travesía 50, calle de un carril por sentido 30).
- **Coche y camión:** el juego ya limita a 80 los camiones en España. Donde el límite es menor de 90, el mapa lleva un área de velocidad que vale para todos: jugador, GPS y tráfico.
- **Sin confirmar en la zona:** todo lo que no sale de una señal vista.

| Vía | Límite real | Coche en el juego | Camión en el juego | Sentido | Metros de juego | Fuente |
|---|---|---|---|---|---|---|
| A-1408 | 90 | 90 | 80 | ambos | 1505 | norma: carretera convencional (RGC art. 48) |
| A-1409 | 90 | 90 | 80 | ambos | 866 | norma: carretera convencional (RGC art. 48) |
| A-1409 | 50 | 50 | 50 | ambos | 321 | OSM |
| A-1410 | 90 | 90 | 80 | ambos | 1588 | norma: carretera convencional (RGC art. 48) |
| A-1415 | 90 | 90 | 80 | ambos | 1302 | norma: carretera convencional (RGC art. 48) |
| A-1702 | 90 | 90 | 80 | ambos | 1351 | norma: carretera convencional (RGC art. 48) |
| A-1702 | 50 | 50 | 50 | ambos | 894 | norma: travesía (RGC art. 50), señal sin ver |
| A-2403 | 90 | 90 | 80 | ambos | 184 | norma: carretera convencional (RGC art. 48) |
| A-2405 | 90 | 90 | 80 | ambos | 1380 | norma: carretera convencional (RGC art. 48) |
| A-2407 | 90 | 90 | 80 | ambos | 717 | OSM |
| A-2407 | 90 | 90 | 80 | ambos | 166 | norma: carretera convencional (RGC art. 48) |
| N-211 | 90 | 90 | 80 | ambos | 2247 | norma: carretera convencional (RGC art. 48) |
| N-211 | 90 | 90 | 80 | ambos | 3192 | OSM |
| N-211 | 90 | 90 | 80 | ambos | 1135 | OSM; OSM dice 100, pero desde 2019 el maximo sin separacion fisica es 90 |
| N-232 | 90 | 90 | 80 | ambos | 1675 | norma: carretera convencional (RGC art. 48) |
| N-232 | 90 | 90 | 80 | ambos | 1787 | OSM |
| N-232 | 80 | 80 | 80 | ambos | 342 | OSM |
| N-232 | 70 | 70 | 70 | ida | 187 | señales R-301 vistas en vídeo aLLAy9NP_SM (70 en el km 131,18 y 90 en el 131,97), sitio aproximado |
| N-232a | 90 | 90 | 80 | ambos | 759 | norma: carretera convencional (RGC art. 48) |
| N-420 | 90 | 90 | 80 | ambos | 361 | OSM |
| TE-35 | 90 | 90 | 80 | ambos | 1419 | norma: carretera convencional (RGC art. 48) |
| TE-V-1336 | 90 | 90 | 80 | ambos | 2156 | norma: carretera convencional (RGC art. 48) |
| TE-V-7032 | 90 | 90 | 80 | ambos | 948 | norma: carretera convencional (RGC art. 48) |
| TE-V-7033 | 90 | 90 | 80 | ambos | 1019 | norma: carretera convencional (RGC art. 48) |
| acceso | 90 | 90 | 80 | ambos | 125 | norma: carretera convencional (RGC art. 48) |
| calle | 30 | 30 | 30 | ambos | 196 | norma: calle de un carril por sentido (RGC art. 50) |
| enlace | 90 | 90 | 80 | ambos | 111 | norma: carretera convencional (RGC art. 48) |
