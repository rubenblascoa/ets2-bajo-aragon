# Radares fijos

Requisito de Rubén (2026-12-28): los radares del mod van donde están en la vida real, con su sentido y su límite.

Fuente: OpenStreetMap (ODbL), descargado el 2026-12-28 con `scripts/datos/radares.py`. Los cinco están en la [lista oficial de la DGT](https://nap.dgt.es/datex2/dgt/PredefinedLocationsPublication/radares/content.xml) publicada el 18/12/2025, con el mismo sitio y sentido (comprobado el 2026-12-29). El límite solo sale de OSM: falta verlo en la zona.

| Carretera | Punto km | Lugar | Vigila el sentido | Límite | Posición |
|---|---|---|---|---|---|
| N-232 | 169,82 | Venta del Barro (cerca de Híjar) | Alcañiz | 90 | 41.21121, -0.46718 |
| N-232 | 137,82 | Cruce con la N-211 | Alcañiz | 90 | 41.05180, -0.17622 |
| N-232 | 128,95 | Polígono Las Horcas | Alcañiz | 90 | 41.01965, -0.09445 |
| N-211 | 228,15 | Entrada de Calanda | Teruel | 90 | 40.95325, -0.22787 |
| N-420 | 776,98 | Calaceite | Alcañiz | 80 | 41.01711, 0.19930 |

Hay otro en 40.67621, -0.96342 (límite 80), fuera de la comarca, hacia Teruel.

## En el juego
- Comprobado: ETS2 tiene multa por velocidad con icono de cámara (`def/police_data.sii`) y carteles de radar que miden (`def/sign/template/speed_camera_*.sii`, con versiones de 70, 90 y Francia).
- En España SCS usa la cabina `ibe_2m002` (`speedcamera_01_es_ibe`), en 11 sitios de Iberia, sin ningún disparador al lado.
- **En la v0.1 (dos):** N-232 km 137,82 y km 128,95. Los otros tres quedan fuera de la zona construida.
- **La cabina sola no multa.** Lo hace un disparador en su carril: condición `check_and` con `speed 87 500` y acción `offence` con el número 3, «speeding (camera)» en `def/police_data.sii`. El patrón es el de los controles de SCS en el mapa base.
- **Medido en el juego aislado (2026-12-29)** con un radar de prueba en una calle de 30: a 47 km/h, multa de 600 € con el icono de cámara y el texto «+17 km/h». La condición va en km/h. Sin ella, el juego multa aunque se vaya por debajo del límite.
- **Umbral:** 80, que es lo que el juego aplica al jugador en estas carreteras, más 7 de margen. El margen es una elección nuestra, sin fuente comprobada. Con el BMW pasa lo mismo: el juego lo trata como camión.
- **Pendiente de Rubén:** pasar por los dos radares de verdad.
