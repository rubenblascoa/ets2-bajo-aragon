# Guía de estilo

Lo aprendido en el tramo de muestra (N-232a, de la gasolinera a la rotonda de la N-211a). Se aplica al resto del mapa. **Provisional hasta que Rubén apruebe el aspecto del tramo.** Los valores salen del código; si se cambia uno, se cambia en los dos sitios.

## Carretera
| Qué | Fuera de población | En población |
|---|---|---|
| Aspecto de la calzada | `1_ibe` | `2_ibe` (más gastado) |
| Borde | arcén `ibe_sh_15` (acaba a 6,25 m del eje) | acera `ibe_sw_3m_a` (acaba a 8,25 m) |
| Línea central | `broken` | `broken` |

- Parches de asfalto: curva `ibe_14016`, alternando sus tres aspectos.
- Paso de cebra: modelo `dlc_no_457`, variante `vis`, a 1,5 cm del suelo. No tiene colisión. La variante `cross` de `ibe_14013` **no** es un paso de cebra: es una línea discontinua.
- Nada con colisión a menos de 7,5 m del eje en población.

## Suelos
Dos suelos por cuadro y una opacidad de 0 a 15. La opacidad es por cuadro, no se difumina sola: la transición tiene que ocupar varios cuadros. El uso del suelo sale de OSM (`scripts/red/usos.py`).

| Uso | Suelo | Vegetación (superficie por planta: más alto = menos plantas; medianas de SCS) |
|---|---|---|
| Pasto | `dlc_it_31` | `10ibe` (300) |
| Labrado / rastrojo | `ibe_26` / `dlc_it_32` | ninguna |
| Olivar | `ibe_09` | `5ibe` (80) |
| Matorral | `ibe_01` | `v2_61i` (300), `3ibe` (160) |
| Pinar | `ibe_12` | `pines_01_ibe` (400), `pines_03_ibe` (300) |
| Roca | `ibe_19` | `1ibe` (100) |
| Regadío y parques | `dlc_fr_3` | `2ibe` (350) |
| Ribera | `dlc_fr_4` | `12ibe` (260), `v2_75` (600) |
| Casco urbano | `ibe_07` | arbolado de calle `v2_66i` (800), un tramo de carretera sí y otro no, alternando lado |

OSM no dice en qué fase está cada campo: dos de cada cinco van labrados y el resto en rastrojo. Es una suposición.

## Edificios
- Posición, fachada, fondo y plantas: Catastro. El modelo es el de Iberia que más se acerca; no son réplicas.
- El mismo modelo con la misma variante no se repite a menos de 100 m.
- Las casas entre medianeras se pegan a la anterior.
- Se ven a 500 m, o a 900 m si pasan de 14 m de alto; en el casco, a 320–450 m, y a 700 m las altas. El castillo, a 1500 m.
- Sin vegetación alta a menos de 75 m del castillo, para que no lo tape.

## Mobiliario y señales
- Farolas `ibe_0u004` cada 28 m por lado, alternadas, a 7,6 m del eje. Se encienden solas de noche.
- Contenedores `dlc_fr_22`, `dlc_fr_25` y `dlc_fr_23` en grupos de tres; marquesina `ibe_11008`; papelera `dlc_no_243`; banco `dlc_no_197`.
- Muros `ibe_1200b` e `ibe_1200e`; vallas `ibe_12006`.
- Carteles de rotonda: se escriben en `data/destinos.csv` y los dibuja `scripts/red/carteles.py`.
- Entrada y fin de población: `data/poblaciones.csv`.

## Rendimiento
Como mucho un 10 % menos de FPS que la media de Lleida, Zaragoza y Teruel. Se mide con `scripts/fps.sh`. Resultados y límites de la medida: [metricas.md](metricas.md).

## Errores que no hay que repetir
- **Dar por buena una medida demasiado igual.** Los primeros FPS salían clavados porque la cámara no se movía. `fps.sh` comprueba ahora cada orden en el registro.
- **Calcular posiciones con la recta entre nodos.** En las curvas se desvía varios metros: usar el eje de `data/red.json`.
- **Suponer variantes y aspectos.** Se miran con `ba11 aspectos`; un nombre mal puesto lo caza el validador.
- **Repetir nombres de unidad entre ficheros de carteles.** Tienen que ser únicos en todo el mod.
- **Usar una categoría como prueba de origen.** Un modelo `dlc_…` puede estar en el juego base. Lo decide el validador, que solo mira base e Iberia.
