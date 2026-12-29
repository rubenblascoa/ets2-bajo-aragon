# Etapa 2B: inventario de la realidad (primera parte hecha, falta el vídeo)

**Estado:** el inventario tiene todo lo que dan los datos abiertos para la N-232, la N-211 y sus travesías dentro del término de Alcañiz. **No está completo:** los datos abiertos casi no traen señales. Se completa con el vídeo de Rubén ([guia-video.md](guia-video.md)).

## Qué hay
993 elementos en [../data/inventario.csv](../data/inventario.csv). Cobertura por carretera y tipo: [metricas.md](metricas.md).

| Bien cubierto | A medias | Sin ningún dato |
|---|---|---|
| radares, hitos kilométricos, cruces, puentes, rotondas, stops y cedas de incorporación | límites (15, deducidos), destinos de ramales (18, sin cartel), paradas, pasos de peatones, naves | peligro, curvas, prohibiciones, adelantamiento, inicio y fin de pueblo, límites de altura y peso, turísticas, quitamiedos, marcas viales, semáforos |

"Sin ningún dato" no quiere decir que no existan: quiere decir que nadie los ha apuntado en OSM.

## Reglas del inventario
- **Verificado = sí** solo si lo confirman dos fuentes independientes, o Rubén con vídeo, foto o visita. Ahora mismo son 4: dos radares (DGT y OSM) y los hitos N-232 km 131 y N-211 km 246 (IGN y OSM).
- **Deducido:** los límites salen de donde OSM cambia el límite de la vía. Son una pista, y lo dice la nota.
- **sentido:** creciente (hacia Zaragoza en la N-232, hacia Caspe en la N-211), decreciente, ambos o incorporación (la vía que entra).
- **lado:** derecha o izquierda mirando en kilómetros crecientes.
- **fecha:** la del dato en su fuente, no la de la descarga.
- **estado:** el del elemento (en servicio, ruina, obras). "desconocido" si no se ha visto.
- **id:** dice de dónde sale (`osm:`, `ign:`, `dgt:`, `cat:`, `campo:`) y no cambia al regenerar.
- Parcelas y líneas de OSM pesan 29 MB: van en `data/grande/osm/` y se vuelven a bajar con `scripts/datos/descargar_inventario.py`.
- Lo que compruebe Rubén va en `data/inventario_campo.csv`, con las mismas columnas. Manda sobre lo demás y no se pierde al regenerar.

## Precisión
- **Punto kilométrico:** quitando cada hito del IGN y calculándolo con los demás, el error mediano es de 12 m en la N-232 y 22 m en la N-211. Hay tres saltos de más de 100 m: N-232 km 136 (290 m) y 138 (263 m), y N-211 km 222 (247 m, fuera del término). En esos sitios los kilómetros oficiales no miden 1.000 m: manda el hito.
- **N-211a:** solo tiene un hito oficial (244). Sus kilómetros son aproximados.
- **Radares:** los cinco de [radares.md](radares.md) coinciden con la lista oficial de la DGT, también en el sentido. La lista es del 18/12/2025. El límite de cada uno sigue saliendo solo de OSM.

## Fuentes
| Fuente | Resultado |
|---|---|
| OSM, IGN, Catastro | usadas |
| DGT | lista oficial de radares, en `data/dgt/` |
| Ministerio de Transportes | no he encontrado un inventario abierto de señales |
| Mapillary | **pendiente:** hace falta una cuenta y una clave. Licencia de las fotos: CC BY-SA. Si se usan datos sacados con su API, hay que poner su logo y un enlace ([condiciones](https://www.mapillary.com/terms)) |
| Panoramax | cero fotos en la zona |
| Google | no se ha usado |

## Señales en el juego
- Norma vigente: catálogo del [Real Decreto 465/2025](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-12199), en vigor desde el 1 de julio de 2025. Las 454 señales, con su código, en `data/senales_oficiales.csv`. Las señales antiguas pueden seguir puestas mientras duren, así que **se copia la que haya de verdad**, sea del catálogo viejo o del nuevo.
- `data/senales_juego.csv`: 37 señales con modelo español en el juego y 24 códigos sin modelo reconocible. Elegidas por el nombre del modelo: **nadie las ha visto todavía en el juego**. Algunas de las 24 pueden estar con otro nombre: `pedestrians_es`, `bend_road_left_es` y `main_road_left_es` existen, pero no sé a qué código corresponden.
- Faltan, entre otras: límites de altura y peso, no adelantar para camiones, paso de peatones, animales, curvas peligrosas seguidas y **los hitos kilométricos**. Solo se crean las que aparezcan en el vídeo.

## Camiones
- OSM no tiene ninguna restricción de altura, peso o camiones en estas carreteras, ni puentes que crucen por encima. No demuestra que no las haya: se mira en el vídeo.
- La DGT regula los camiones en la N-232 (km 120 a 166) y la N-211 (km 228 a 270) durante el Gran Premio ([resolución de 2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-1255), por contrastar en el texto). Es temporal: no afecta al juego.

## La escala: no caben todas (decisión pendiente de Rubén)
El encargo dice que a 1:1 caben todas las señales. El mapa va a la escala del juego (decisión 007) y allí no es así:

| Carretera | Real | En el juego | Hueco por sentido, a una señal cada 40 m |
|---|---|---|---|
| N-232 | 23,6 km | 3,0 km | 74 |
| N-211 | 21,8 km | 2,7 km | 67 |
| N-232a | 5,2 km | 2,2 km | 55 |
| N-211a | 2,5 km | 1,3 km | 32 |

Los 40 m son una propuesta: a 90 km/h son 1,6 segundos entre señal y señal.

**Propuesta:** van todas las A, en su orden real. Si dos iguales seguidas no caben, se juntan en una y se apunta como "agrupado". Los kilométricos llevan su número real, pero no puede ir uno por kilómetro en todas partes. Los destinos y distancias de los carteles son los reales, aunque en el juego se tarde menos.

## Control
`python scripts/inventario/comparar.py v1.0` compara el inventario con lo puesto en el mapa: colocado, movido, agrupado, quitado o pendiente. Falla si algo cambia sin motivo o no se llega al mínimo de la versión. Hoy sale todo pendiente, porque no hay nada construido. El generador tendrá que escribir `salida/colocados.csv` desde la etapa 3.

## Falta para cerrar la etapa
1. Vídeo de las dos carreteras en los dos sentidos.
2. Pasarlo al inventario.
3. Que Rubén compruebe 30 elementos al azar (`python scripts/inventario/muestra.py` hace la lista). Tiene sentido cuando estén las señales del vídeo.
