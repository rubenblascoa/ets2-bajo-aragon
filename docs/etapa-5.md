# Etapa 5: Alcañiz, servicios y alrededores (v0.3.6)

Fecha de cierre: 2027-01-02. Decisiones: 027 a 040.

## Estado
| Estado | Resultado |
|---|---|
| Compila | Sí. 20 pruebas de C# y 9 de Python pasadas; validador con 0 errores y 140 avisos |
| Carga sin errores en `game.log.txt` | Sí, en el juego aislado. Solo sale `bre_tra1`, que es del propio juego |
| Rubén lo ha probado en el juego | **Solo la ciudad, en la v0.3.2** («esta perfe la cuidad»). De la v0.3.3 a la v0.3.6, pendiente |

## Hecho
- Alcañiz entera a tamaño real: calles, relieve, río, puentes, castillo, Santa María, plaza de España, torreones, Glorieta, fuente de los 72 caños, plaza de toros, estación de autobuses, los dos hospitales y tres estatuas.
- Comercios y gasolineras con su nombre, señales y flechas de dirección, límites en el navegador.
- Dos talleres, garaje, aparcamiento de camiones, cuatro gasolineras y cuatro empresas (tres en la ciudad y una en MotorLand).
- MotorLand Aragón y La Estanca a tamaño real, con entrada por carretera.
- FPS: entre 49 y 60 en los seis puntos medidos ([metricas.md](metricas.md)).

## Qué falta o no está comprobado
- **Sin probar:** una entrega completa con remolque largo, dormir y comprar el garaje. El perfil de prueba del juego no lo permite ([prueba-servicios.md](prueba-servicios.md)).
- **Sin comparar con fotos de Rubén:** ningún hito tiene todavía su comparativa foto y captura.
- El segundo taller del encargo (Calanda o Alcorisa) se hará con su pueblo, en la etapa 7.
- El polígono Las Horcas aún no tiene empresas propias.
- El juego avisa de demasiados elementos («too many map items») en algunos puntos de la ciudad. No se ha visto que afecte, pero no se ha corregido.
- Simplificaciones: pasos elevados a ras de calle (039), pasadizos cerrados (040) y lo apuntado en la 036 y la 038.
- Hacia dónde miran las estatuas, sus alturas y el fondo del embalse son estimaciones.

## Qué tiene que hacer Rubén
1. Entrar en MotorLand por la TE-V-1336, dar una vuelta a la pista y bajar a La Estanca.
2. Coger un trabajo en el paddock y entregarlo en Alcañiz con el remolque.
3. Dormir en el aparcamiento de camiones y comprar el garaje.
4. Decir si sigue temblando el volante en algún sitio.
