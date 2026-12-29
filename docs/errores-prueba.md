# Errores vistos por Rubén en el juego

Prueba del 2026-12-29, en BMW, de Zaragoza a Alcañiz. Rubén pidió apuntarlos y corregirlos todos juntos al final.
Capturas (fuera de git): `C:/Users/Ruben/ets2-mcp/data/ba11juego/fotos/ruben_v0*`.

| N.º | Versión | Dónde | Qué pasa | Causa | Estado |
|---|---|---|---|---|---|
| 1 | 0.2.0 | Zaragoza y su salida (-49568, 44623) | Matorrales en el aire y coche clavado | Losetas grandes de terreno por encima de lo de SCS | Corregido en 0.2.1. Rubén ha visto limpia la calle; el punto del atasco, sin repetir |
| 2 | 0.2.1 | Rampa de la ciudad a la N-232 (-50108, 45110) | Flechas amarillas, no deja pasar | Bloqueos de SCS sin quitar | Corregido en 0.2.2. Rubén ha pasado por la rampa; la de vuelta, sin probar |
| 3 | 0.2.2 | Empalme de la autovía de Zaragoza con la N-232, 11:34 (-50243, 45961 a -50108, 46079) | Matorrales altos cruzan los dos carriles | Las plantas del terreno de debajo atravesaban el asfalto; la vegetación solo respetaba nuestra red. No era la curva, como se sospechó | Corregido en 0.2.3 por cálculo. **Sin ver en el juego** |
| 4 | 0.2.2 | N-232, 11:36 | Plantas sueltas en la calzada | La misma: loseta grande bajo la fina | Corregido en 0.2.3 por cálculo. **Sin ver en el juego** |
| 5 | 0.2.2 | N-232 entera | No se reconoce la carretera: sin línea de borde, quitamiedos, hitos ni carteles; matorral repetido a los dos lados | Se generó con un único tipo de carretera y vegetación por clase de suelo | Mejorado en 0.2.4: líneas, arcén, quitamiedos, hitos y campos. **Falta que Rubén lo pruebe** |
| 6 | 0.2.2 | Alcañiz, 11:37 a 11:38 | No se reconoce el pueblo: solo 46 edificios genéricos en una avenida, casi sin color, solares vacíos y el castillo apenas visible | Es un tramo de muestra; falta el casco, las calles, los hitos y el río (etapa 5) | Mejorado: casco y castillo en 0.2.4; río, puentes y nombres en el mapa en 0.2.5. Faltan las calles y los hitos. **Falta que Rubén lo pruebe** |
| 7 | 0.2.2 | Pasada la avenida, 11:38 | La carretera acaba en un muro de hormigón | Final provisional de la red | Aliviado en 0.2.7: señales de sin salida y de obras antes del corte. El corte sigue ahí hasta que se construyan esas rutas (etapas siguientes). **Falta que Rubén lo pruebe** |
| 8 | 0.2.7 | Tramo de autopista (salida de Zaragoza; punto exacto por localizar) | Mal hecho, sin acabar y con trozos de suelo transparentes | El terreno quedaba 1,5 m por debajo de la autovía y se veía a través; SCS dejó 553 m sin rematar | Corregido en la 0.2.9, sin ver en el juego: falta que Rubén lo pruebe |
| 9 | 0.2.7 | Cruces entre carreteras | Quedan trozos sin carretera entre la pieza del cruce y la vía | Las esquinas eran siempre de arcén, también en calles con acera; la bifurcación no tenía ninguna | Corregido en la 0.2.9, sin ver en el juego: falta que Rubén lo pruebe |
| 10 | 0.2.7 | Alcañiz | Casas partidas o cortadas | Por investigar | **Pendiente** |
| 11 | 0.2.7 | Alcañiz | Todo parece igual. Faltan centros de rotonda, badenes (paseo Andrade), pasos de cebra, stops grandes, mucha señalización, la bandera de España, la plaza de toros, el hospital nuevo y su doble carril | Se han puesto casas genéricas antes que lo reconocible | **Pendiente: etapa 5B, adelantada por Rubén** |
| 12 | réplica 1:1 | La Glorieta | Rubén pide la fuente de muchos caños (es la **Fuente de los 72 caños**) | El Catastro y OSM no traen su forma | Hecha en `scripts/replica/monumentos.py`: planta de la ortofoto, 72 cabezas de león contadas; altos a ojo por fotos. Sin ver en el juego |
| 13 | réplica 1:1 | El Corcho (Muro de Santiago) | Rubén pide los torreones | El Catastro los da como viviendas y salían como casas | Hechos los cuatro, con planta de OSM; altura estimada a ojo (11,5 y 12,5 m). Sin ver en el juego |
| 14 | réplica 1:1 | Alcañiz, 21:54 a 21:56 | La ciudad está en el aire en vez de en el suelo | Se instaló suelta, unos 200 m por encima del Alcañiz viejo, para probarla antes de unirla | En curso: unida a las carreteras por sus 8 salidas y a su altura. Sin ver en el juego |
| 15 | réplica 1:1 | N-232, entre Zaragoza y la A-1415, 21:56 | El pasto se mete en la carretera | Por confirmar: el arcén `ibe_sh_asp` se funde con la hierba; SCS usa sobre todo `ibe_sh_15` | **Pendiente** de comparar en el juego |
| 16 | réplica 1:1 | N-232, el mismo sitio | Una zona a 50 en mitad de la nacional sin motivo | Es el 50 de un pueblo real que aún no está hecho | Quitado hasta que exista el pueblo; los cambios de menos de 150 m se juntan. Sin ver en el juego |
| 17 | réplica 1:1 | N-232 entera | Ninguna señal: es dificilísimo ubicarse | Solo había 7 carteles, todos en rotondas | 33 carteles: preseñalización en los cruces y distancias por el camino (`data/carteles_ruta.csv`), y entrada de población en 4 salidas. Sin ver en el juego |

Valoración de Rubén: «es muy pobre», no se ubica ni en el pueblo ni en la autopista. **La v0.2 no está aprobada.**
