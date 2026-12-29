# Etapa 2: documentación y plano (aprobada por Rubén el 2026-12-29)

El mensaje de la etapa estaba escrito para 1:1. Se ha hecho con la escala vigente, 1:19,9 y en su sitio real (decisiones 007 y 010), con los requisitos nuevos de Rubén (011, 012 y 013). Los kilómetros se dan en real y en juego.

![Plano](plano.png)

**Esquemas para verlo de un vistazo:** quince planos en `docs/esquemas/`. Se rehacen con `scripts/datos/esquemas.py` (1 a 3) y `scripts/datos/esquemas2.py` (4 a 15).

## 1. Dónde va y dónde se une
La zona ocupa el hueco entre Zaragoza, Lleida, Tarragona, Castellón y Teruel. Fuera de los enlaces, ninguna carretera nuestra queda a menos de 350 m de una del juego base con Iberia. **Sin comprobar:** montañas y decorado de SCS en cada trazado (en la N-232 hubo que mover tres montañas) y ProMods.

| N.º | Carretera | Punto en el juego (x, z) | Qué hay | Estado |
|---|---|---|---|---|
| 1 | N-232 | -50243, 45961 | autovía cortada `ibe6` | **hecho y conducido por Rubén** |
| 2 | N-211 este | -46398, 46402 | autopista `ibe7`, sin ramal | necesita un cruce nuevo |
| 3 | N-420 | -44570, 48636 | final suelto `ibe18`, unido a la red | aprovechable |
| 4 | N-232 sur | -47271, 51794 | ramal `ibe34`, **no** unido a la red | necesita un cruce nuevo |
| 5 | N-211 oeste | -53417, 48598 | final suelto `ibe14`, unido a la red | aprovechable |
| 6 | A-226 | -53035, 51331 | final suelto `ibe14`, unido a la red | aprovechable |

"Aprovechable" sale de los datos del mapa. Falta ver en el juego si hay muros o carteles que lo cierren, como pasó en Zaragoza.

## 2. Error de los datos
| Comprobación | Resultado |
|---|---|
| Conversión a metros (ETRS89 / UTM 30N) contra 10 vértices geodésicos del IGN | **menos de 1 mm** ([errores.csv](errores.csv)) |
| Ejes de OSM contra 1.135 hitos kilométricos del IGN | mediana 1,1 m; el 90 % por debajo de 3,6 m |
| Edificios de OSM contra Catastro (5 edificios) | 0,2 m o menos. No es prueba independiente: probablemente OSM los copió de Catastro |
| Altitud del MDT25 contra los 10 vértices | de 3 a 15 m por debajo: los vértices están en cimas y el modelo las suaviza |

- Los 1.135 hitos son los que están a menos de 60 m de una carretera nacional o autonómica; el resto (hasta 2.203) son sobre todo de otras vías.
- Origen local: centro de Alcañiz (41,0510, -0,1335), x al este, y al norte. La UTM alarga las distancias un 0,03 % aquí: no se nota.
- **La posición en el juego es otra cosa:** el ajuste a las ciudades de SCS tiene entre 25 m y 1,35 km de error, porque SCS no coloca las ciudades exactas. Por eso el último trozo de cada salida es una unión, no trazado real (24 a 308 m de juego).

## 3. El folleto contra las carreteras de hoy
`referencias/bajo_aragon.jpg` no parece el mapa de mayo de 2003 del que habla el plan: no lleva fecha ni escala y ya dibuja MotorLand. **Si Rubén tiene el de 2003, falta compararlo.**

| Folleto | Hoy (OSM) |
|---|---|
| N-232 y N-211 cruzan Alcañiz | van por la variante; la travesía es N-232a y N-211a |
| N-232 junto a Valdealgorfa | la nacional pasa por fuera; al pueblo se entra por la TE-710 |
| A-225 y A-226 con número | igual |
| Autonómicas y provinciales sin número | A-1409, A-1407, A-1408, A-1406, A-223, A-2407, TE-V-7032 y otras |
| La Ruta del Silencio no aparece | A-1702, 55,6 km |
| Un solo hospital | en OSM hay también un hospital nuevo al norte de la ciudad |

Longitudes en la zona descargada: N-232 142 km, N-211 108, N-420 28, A-1702 56, A-226 110, A-225 25, A-1407 20, A-1408 8 y A-1409 37.

## 4. Qué entra en cada versión
Detalle por tramo en [tramos.csv](tramos.csv), calles en [calles_alcaniz.csv](calles_alcaniz.csv) y pueblos en [pueblos.csv](pueblos.csv).

| Versión | Contenido | km reales | km de juego | Horas de Rubén |
|---|---|---|---|---|
| v0.1 | seis carreteras principales con sus enlaces | 608 | 30,6 | 80 |
| v0.2 | muestra con calidad final: N-232a, de la rotonda oeste al centro | (dentro de v0.3) | unos 0,8 | 40 |
| v0.3 a v0.5 | **todas las calles de Alcañiz**, hitos y servicios | 43 | 21,5 | 415 con los alrededores |
| v0.3 a v0.5 | La Estanca, circuito, Castelserás, Valmuel y Puigmoreno | 27 | 1,3 | (en la fila de arriba) |
| v0.6 | Ruta del Silencio, con desvío a Majalinos | 63 | 3,2 | 45 |
| v0.7 | carreteras entre pueblos | 185 | 9,3 | 20 |
| v0.7 | **los 51 pueblos que cruza la carretera** | (dentro de las carreteras) | por fijar | 330 |
| v0.8 y v0.9 | mapa, GPS, tráfico y pulido | | | 60 |
| Aparte | fotos (72) e inventario 2B (20) | | | 92 |
| **Total** | | **unos 926** | **unos 66** | **unas 1080** |

**Las horas son una estimación mía, no una medida.** Cuentan solo tu trabajo: revisar conduciendo, editor, Blender y fotos. No incluyen la memoria. Supuestos: 2 h por km de juego normal, 4 h por km de calle y 6 h por km de la Ruta del Silencio; 25 h por hito grande, 8 a 10 h por hito mediano, 0,1 h por edificio corriente, 12 h por pueblo de más de 1.000 habitantes, 5 h por los demás y 10 h por cruce nuevo. A 40 h por semana son unas 27 semanas. Se corrigen al acabar la v0.2, con horas reales.

**Edificios:** Catastro da 38.103 en 36 municipios, 5.114 de ellos en Alcañiz. Propuesta: unos 2.000 en Alcañiz (los que dan a calle) y, en cada pueblo, toda la primera línea de la travesía.

## 5. Alcañiz con todas sus calles (requisito, decisión 012)
Son **179 calles con nombre y 43,1 km**, incluidos el paseo de Andrade, la avenida Aragón y la calle Mayor. A 1:19,9 es imposible con edificios de tamaño real, así que la ciudad se ensancha:

| Tamaño del casco | Radio en el juego | Calle demasiado pegada a su paralela (menos de 22 m) | Resultado |
|---|---|---|---|
| 1:1 | 1.870 m | 15 % (ya es así de estrecho) | se traga Calanda, Castelserás y Valdealgorfa |
| **1:2 (propuesta)** | 934 m | 41 % | **caben todas; los pueblos se apartan un poco y siguen en su orden** |
| 1:3 | 623 m | 58 % | más de la mitad de las manzanas sin fondo para casas |

- El polígono Las Horcas queda fuera del casco: sus 5,9 km de calle van aparte y no están sumados.
- Anchos de calle y edificios a tamaño real. Lo que encoge es el largo de la calle y el fondo de las manzanas: en el 41 %, una fila de casas sirve para dos calles.
- El ensanche se nota hasta 2,4 km de juego del centro. Más allá, incluidos los seis enlaces, no cambia nada. Los kilómetros de carretera de la tabla están sin contar ese ensanche.
- El tramo de la N-232 ya hecho habrá que rehacerlo en la etapa 3, porque Alcañiz crece.
- Es una excepción a "misma escala en toda la zona": aprobada el 2026-12-29.
- **Riesgo:** 21,5 km de calle con edificios es lo más pesado del mod. Se mide el rendimiento en la v0.2, antes de seguir.

![Alcañiz](plano_alcaniz.png)

## 6. Pueblos de paso (requisito, decisión 013)
Los cruces de carretera con núcleos salen en [pueblos.csv](pueblos.csv): **84 núcleos, 66 cruzados** (51 pueblos y el resto aldeas o masías) y 18 al lado. Entran todos, también los de fuera de la comarca, como Montalbán, Mequinenza, Gandesa o Allepuz.

**Qué quiere decir "igual que en la realidad" aquí:** la misma travesía, con sus curvas y cruces, las mismas casas de primera línea y en el mismo orden, con su altura y color, la iglesia, la plaza y las señales. **Lo que no puede ser igual es el largo:** la travesía de Alcorisa mide 2,4 km reales, y de Alcorisa a Calanda hay solo unos 770 m de juego. Propuesta: 1:2 en los pequeños y alrededor de 1:5 en los grandes, quitando casas repetidas y nunca las reconocibles. El tamaño de cada uno se fija en la etapa 3.

- Los de al lado de la carretera (Morella, Falset, Traiguera...) se ven desde ella, con su silueta y su entrada.
- Las calles interiores de estos pueblos no entran, salvo que tú digas lo contrario.
- La lista mide distancias en OSM: revísala, porque conoces la zona.
- Falta bajar el Catastro de los pueblos de fuera de los 36 municipios.

## 7. Recortes propuestos
1. **Ruta del Silencio:** tiene 181 curvas de más de 30°. Con radio de 50 m (supuesto mío) harían falta 11,4 km de juego y hay 2,8. Entra entera de punta a punta, pero con **unas 40 a 45 curvas**, las más conocidas. Lo mismo con la A-226: 306 curvas, de las que caben unas 130.
2. **Circuito:** el real ocupa 2,0 × 0,6 km. Entra la entrada, el edificio de boxes, una tribuna y un trozo de pista visible, **sin vuelta completa**.
3. **La Estanca:** lámina de agua reducida, con su orilla y el observatorio de aves.
4. **Alcorisa - Berge - Molinos - Ejulve:** buena parte queda pegada a otra carretera. Berge y Molinos entran, pero sin seguir hasta Ejulve.

**Si falta tiempo, se quitan carreteras enteras, no pueblos sueltos, en este orden:** A-1407 y A-1408, Las Parras, Seno, La Cerollera y A-223. Alcañiz con todas sus calles, sus alrededores, las seis salidas y la Ruta del Silencio no se tocan.

## 8. Datos
Descargados: OSM, MDT25 del IGN de toda la zona, edificios de Catastro de 36 municipios, 140 vértices y 2.203 hitos kilométricos. Fuentes y huellas: [../data/ign/fuentes.csv](../data/ign/fuentes.csv).

**Falta el LiDAR, y hay que bajarlo a mano.** Es para la altura de los edificios y las paredes de roca. Pasos: [LiDAR 3.ª cobertura del CNIG](https://centrodedescargas.cnig.es/CentroDescargas/lidar-tercera-cobertura), filtrar por municipio y guardar los `.laz` en `data/grande/lidar/`. Hojas de 1×1 km; el número es la esquina suroeste en km UTM 30N (este-norte). No he comprobado cómo nombra el CNIG los archivos: si usa la esquina noroeste, el norte es uno más.

| Sitio | Hojas | Prioridad |
|---|---|---|
| Castillo, Santa María, plaza y puente | 740-4548, 741-4547, 741-4548 | 1 |
| Travesía oeste y La Estación | 738-4548, 739-4548, 739-4549 | 1 |
| Órganos de Montoro | 706-4507, 707-4505 | 1 |
| Circuito y La Estanca | 734-4551, 735-4549, 735-4550, 735-4551, 736-4551 | 2 |
| Pueyos y Las Horcas | 739-4550, 743-4545, 744-4544 | 2 |
| Villarluengo | 708-4502 | 2 |
| Valloré, Montoro y Majalinos | 702-4507, 703-4507, 702-4513 | 3 |

**Radares:** tres de los cinco (N-232 km 169,8, N-211 km 228,15 y N-420 km 776,98) salen también en listados de prensa del motor. En la 2B se descargó la lista oficial de la DGT y los cinco coinciden.
