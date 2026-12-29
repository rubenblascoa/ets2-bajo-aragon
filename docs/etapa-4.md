# Etapa 4: tramo de muestra (v0.2.0)

Fecha: 2026-12-29. Elección del tramo: decisión 019. Reglas que salen de aquí: [guia-de-estilo.md](guia-de-estilo.md).

## Estado
| Estado | Resultado |
|---|---|
| Compila | Sí. Pruebas de C# y de Python pasadas; validador con 0 errores y 12 avisos (los finales de carretera ya conocidos) |
| Carga sin errores en `game.log.txt` | Sí, en el juego aislado. Solo sale `bre_tra1`, que es del propio juego |
| Rubén lo ha probado en el juego | **No. Pendiente** |

## Hecho
- 46 edificios a partir de Catastro (en ese tramo hay 99) y el castillo al fondo, con un modelo provisional de Iberia.
- Suelos y vegetación según el uso real del terreno, en toda la red.
- Aceras, farolas, pasos de cebra, paradas, contenedores, bancos, muros, parches y arbolado de calle.
- 7 carteles de rotonda y la entrada y el fin de «ALCAÑIZ».
- Noche: farolas, ventanas y escaparates encendidos.
- Rendimiento medio dentro del límite del 10 %. El 1 % bajo **no** se ha podido medir bien ([metricas.md](metricas.md)).

## Qué falla o no está comprobado
- Dos veces el camión de la prueba no arrancó, siempre en el primer punto de la tanda, a la salida de la rotonda de la N-211a. Repetido tres veces más, pasó a 24–26 km/h. No sé la causa segura; una de las veces había un autobús delante.
- El castillo se ve pequeño y sale entre los pinos.
- Un cartel de rotonda queda tapado en parte por una farola.
- Quedan manchas de tierra con el borde recto.
- No hay coches aparcados (no encontré un modelo fijo) ni hitos kilométricos (hay que modelarlos).
- El sitio exacto de la señal «ALCAÑIZ» y los destinos de los carteles están sin confirmar en la calle.
- Falta medir el tiempo de carga.

## Qué tiene que hacer Rubén
1. Activar `Bajo Aragón` 0.2.0 y entrar en Alcañiz desde Zaragoza por la N-232a, de día y de noche.
2. Hacer una captura y una foto real desde cada uno de estos puntos. En el juego: cámara libre (tecla 0) y en la consola `goto` con las coordenadas.

| Punto | `goto` | Dónde hacer la foto real |
|---|---|---|
| 1 | `goto -49612;17;48057;-1.45;0` | entrada al casco, antes de la gasolinera, hacia el centro |
| 2 | `goto -49430;19;48078;-1.98;-0.05` | pasada la gasolinera, hacia el centro |
| 3 | `goto -49354;17.7;48110;-2.017;0` | mitad de la avenida, con el castillo al fondo |
| 4 | `goto -49285;15.1;48143;-2.069;0` | llegando a la rotonda |
| 5 | `goto -49143;13.6;48177;-1.95;0` | pasada la rotonda, hacia la N-211a |

3. Decir qué es lo que más canta. Se arreglan las tres primeras cosas y se repite.
