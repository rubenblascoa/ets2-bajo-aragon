# Etapa 2B: inventario de la realidad

**Estado:** hecho con los datos abiertos y con vídeos de YouTube, como pidió Rubén. **Falta** que Rubén compruebe 30 elementos ([comprobacion_30.csv](comprobacion_30.csv)) y los huecos de la tabla de vídeos. Rubén mandó seguir con las etapas siguientes sin esperar (decisión 015).

## Qué hay
1.166 elementos en [../data/inventario.csv](../data/inventario.csv). Cobertura por carretera y tipo: [metricas.md](metricas.md).

| Bien cubierto | A medias | Sin ningún dato |
|---|---|---|
| radares, hitos kilométricos, cruces, puentes, rotondas, stops y cedas de incorporación; señales de los sentidos con vídeo | sitio exacto de cada señal, paradas, pasos de peatones, naves, pantallas acústicas | señales de la travesía, inicio y fin de pueblo, semáforos, quitamiedos y marcas viales tramo a tramo, límites de altura y peso |

## Señales sacadas de YouTube
191 señales, 37 confirmadas por un vídeo de otro autor. Se vieron en el navegador, sin descargar ni guardar imágenes. Lista de vídeos: `data/videos/videos.csv`; en qué segundo sale cada señal: `data/videos/observaciones.csv`.

| Tramo | Hacia km crecientes | Hacia km decrecientes |
|---|---|---|
| N-232, de Valdealgorfa a la variante (km 127 a 136) | visto | la variante y del km 131 al 127 (vídeo R) |
| N-232, de Alcañiz hacia Híjar (km 136 a 149) | visto, con señales sin leer: el vídeo va muy acelerado | **sin vídeo** |
| N-211, hacia Calanda (km 233 a 241) | visto | visto |
| N-211, variante y hacia Caspe (km 241 a 254) | visto | visto desde el km 255 (vídeo R, 2026-12-08); la mitad de los triángulos no se leen |
| Travesía de Alcañiz | vídeo de 2016 a 1080p ([docs/referencias.md](referencias.md)): vale para fachadas y muros, **no para dar por buenas las señales** | igual |

- **Sitio aproximado:** sale de interpolar entre hitos, rotondas y viaductos. Quitando cada punto y calculándolo con los demás, el error mediano es de 84 m reales y el mayor de 297 m, es decir, 4 y 15 m en el juego. Para colocar vale; para medir, no.
- **Lo que no se leía está dicho en la nota**, no rellenado.
- Había obras en la variante el día del vídeo A: son temporales y no se han apuntado.

"Sin ningún dato" no quiere decir que no existan: quiere decir que nadie los ha apuntado en OSM.

## Reglas del inventario
- **Verificado = sí** solo si lo confirman dos fuentes independientes, o Rubén con vídeo, foto o visita. Ahora mismo son 47: dos radares, los hitos vistos y las 37 señales de vídeo confirmadas.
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
- **Variante de la N-211:** el eje pasaba por el pueblo y sus kilómetros salían mal. Corregido: ahora coincide con los hitos 243, 244 y 245. Alrededor del 240 y del 243 hay saltos de unos 470 m.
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
| YouTube | siete vídeos, solo mirados |
| Google Maps y Street View | no se han usado |

## Señales en el juego
- Norma vigente: catálogo del [Real Decreto 465/2025](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-12199), en vigor desde el 1 de julio de 2025. Las 454 señales, con su código, en `data/senales_oficiales.csv`. Las señales antiguas pueden seguir puestas mientras duren, así que **se copia la que haya de verdad**, sea del catálogo viejo o del nuevo.
- `data/senales_juego.csv`: 37 señales con modelo español en el juego y 24 códigos sin modelo reconocible. Elegidas por el nombre del modelo: **nadie las ha visto todavía en el juego**. Algunas de las 24 pueden estar con otro nombre: `pedestrians_es`, `bend_road_left_es` y `main_road_left_es` existen, pero no sé a qué código corresponden.
- Faltan, entre otras: límites de altura y peso, no adelantar para camiones, paso de peatones, animales, curvas peligrosas seguidas y **los hitos kilométricos**. Solo se crean las que aparezcan en el vídeo.

## Camiones
- OSM no tiene ninguna restricción de altura, peso o camiones en estas carreteras, ni puentes que crucen por encima. No demuestra que no las haya: se mira en el vídeo.
- La DGT regula los camiones en la N-232 (km 120 a 166) y la N-211 (km 228 a 270) durante el Gran Premio ([resolución de 2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-1255), por contrastar en el texto). Es temporal: no afecta al juego.

## La escala: no caben todas (decisión 014)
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

## Falta
1. Que Rubén compruebe los 30 elementos de [comprobacion_30.csv](comprobacion_30.csv).
2. Vídeo o fotos de los huecos: N-232 de Híjar a Alcañiz, N-211 de Caspe a Alcañiz y toda la travesía. Guía: [guia-video.md](guia-video.md).
