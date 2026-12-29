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

Valoración de Rubén: «es muy pobre», no se ubica ni en el pueblo ni en la autopista. **La v0.2 no está aprobada.**
