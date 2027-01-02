# Créditos y licencias

Cada dato, textura o modelo nuevo se apunta aquí **antes** de usarlo.

## Datos
| Archivo | Origen | Licencia | Se usa en el mod |
|---|---|---|---|
| `data/osm/*` | OpenStreetMap, descargado el 2026-12-28 | ODbL 1.0, © colaboradores de OpenStreetMap | sí: trazado de la N-232 |
| `data/ruta_escala.json`, `data/prueba_c.json` | derivados de OpenStreetMap; el segundo también del MDT05 | ODbL 1.0 | el primero, sí |
| `data/ign/mdt5_a1409.*` | MDT05 del IGN, recorte | CC BY 4.0, obra derivada de MDT05 CC-BY 4.0 scne.es | no: solo en la prueba C |
| `data/ign/hitos_km.json`, `data/ign/vertices.json` | IGN, hitos kilométricos y vértices geodésicos, 2026-12-29 | CC BY 4.0 scne.es (comprobada en el servicio de elevaciones; por confirmar en estos dos) | no: comprobaciones |
| `data/edificios.json`, `data/hitos_medidas.json` | cálculo propio sobre edificios INSPIRE de la Dirección General del Catastro y MDT25 del IGN | uso gratuito citando a la D. G. del Catastro; MDT25 CC BY 4.0 scne.es | todavía no |
| `data/tramos.json`, `data/tramos_reales.json`, `data/calles_alcaniz.json`, `docs/tramos.csv`, `docs/calles_alcaniz.csv`, `docs/pueblos.csv` | derivados de OpenStreetMap | ODbL 1.0 | todavía no |
| `data/dgt/radares.xml` | DGT, Punto de Acceso Nacional, publicado el 2025-12-18 | reutilización de información pública; **condiciones exactas por confirmar** | no: comprobaciones |
| `data/videos/*` | señales vistas en siete vídeos de YouTube (títulos y enlaces en `videos.csv`) | solo anotaciones propias: no hay imágenes ni vídeo | no: comprobaciones |
| `data/inventario.csv` | derivado de OSM, IGN, DGT y Catastro, más lo visto en vídeos | ODbL 1.0 | sí: un límite de velocidad visto en vídeo |
| `data/red.json`, `data/velocidades.json`, `docs/velocidades.md` | derivados de OpenStreetMap; las velocidades, también del inventario y del Reglamento General de Circulación | ODbL 1.0 | sí: carreteras, cruces, señales y límites |
| `data/grande/osm/suelo.json` (fuera de git) | usos del suelo de OpenStreetMap, bajados con `scripts/datos/descargar_osm.py` | ODbL 1.0 | sí: suelos y vegetación |
| `data/fachadas_tramo.json`, `data/tramo_vestido.json` | cálculo propio sobre edificios INSPIRE de la Dirección General del Catastro y `data/inventario.csv` | uso gratuito citando a la D. G. del Catastro; ODbL 1.0 | sí: edificios y mobiliario del tramo |
| `data/destinos.csv`, `data/carteles.json`, `data/poblaciones.csv`, `mod/def/sign/*` | propio; destinos según el inventario | GPL v2 | sí: carteles |
| `data/grande/ign/mdt25.tif` (fuera de git) | MDT25 del IGN | CC BY 4.0, obra derivada de MDT25 CC-BY 4.0 scne.es | sí: relieve |
| `data/grande/pnoa/*`, `data/grande/ign/mdt05_alcaniz.tif` (fuera de git) | Ortofoto PNOA y MDT05 del IGN, 2026-12-29 | CC BY 4.0 scne.es | todavía no; en `docs/esquemas/17` a `22` |
| `data/osm/reconocible.json` | OpenStreetMap, 2026-12-29 | ODbL 1.0, © colaboradores de OpenStreetMap | todavía no |
| `docs/readme/*` | dibujo propio con `scripts/datos/readme_arte.py`: capturas propias del juego aislado (el juego y sus modelos son de SCS Software), trazados y calles de OpenStreetMap, MDT25 y ortofoto PNOA del IGN, edificios del Catastro | capturas propias; ODbL 1.0, © colaboradores de OpenStreetMap; CC BY 4.0 scne.es | no: README |
| `docs/esquemas/16` a `22` | dibujo propio con Catastro (edificios INSPIRE, transformados), OSM, PNOA y MDT05 | las de cada fuente | no |
| `data/senales_oficiales.csv` | BOE, Real Decreto 465/2025, anexo I | texto legal | no: consulta |
| `data/senales_juego.csv` | cálculo propio: nombres de modelos del juego, sin los modelos | GPL v2 | todavía no |
| `data/escala_juego.json` | cálculo propio | GPL v2 | sí |
| `referencias/bajo_aragon.jpg` | folleto turístico de la Comarca, aportado por Rubén | **derechos de terceros, sin licencia** | no: solo para mirar |

El repositorio es público desde el 2027-01-01. `referencias/bajo_aragon.jpg` se queda por decisión de Rubén (035): no es nuestro ni entra en la licencia del proyecto; si su dueño lo pide, se quita.

## Texturas y modelos
| Archivo | Origen | Licencia |
|---|---|---|
| `mod/icono.jpg` | propio, dibujado con `scripts/datos/icono.py` | GPL v2 |
| `mod/model/ba11/*.dds` | propias, dibujadas con `scripts/replica/texturas.py`; colores medidos en la ortofoto PNOA (CC BY 4.0 scne.es) | GPL v2 |
| Portadas de `scripts/replica/portadas.py` y colores de los bloques altos | 38 fotos libres de Wikimedia Commons, solo miradas: ninguna va en el mod. Lista en [docs/fotos-libres.md](docs/fotos-libres.md) | la de cada foto |
| `mod/model/ba11/rotulo.dds` | propia: nombres reales de comercios en letra DejaVu, sin copiar logos (decisión 032). Sitios: OpenStreetMap (ODbL), portales de CartoCiudad (IGN, CC BY 4.0 scne.es), directorios de comercios y visita a mapas públicos solo para mirar | GPL v2; los nombres son de sus dueños |
| Estación de autobuses y hospitales (`scripts/replica/propios.py`) | modelos propios: planta de OpenStreetMap (estación) y del Catastro (hospitales), alturas del IGN. Fotos de prensa solo miradas, sin copiar ninguna | ODbL 1.0; Catastro e IGN, con cita | todavía no |
| `data/circuito.json`, `data/osm/circuito.json` | trazado, viales, edificios, gradas y vallas de OpenStreetMap, extraídos el 2027-01-02, con La Estanca; alturas del MDT05 (IGN) y gradas medidas en la ortofoto PNOA (CC BY 4.0 scne.es), las dos fuera de git | ODbL 1.0, © colaboradores de OpenStreetMap | sí, desde la v0.3.6 |
| `data/silencio.json`, `data/silencio_casas.json`, `data/grande/osm/suelo_silencio.json` (fuera de git) | Ruta del Silencio: trazado y usos del suelo de OpenStreetMap (2027-01-02); casas de los edificios INSPIRE de la Dirección General del Catastro, movidas al borde de nuestra carretera; alturas del MDT25 (IGN, CC BY 4.0 scne.es) | ODbL 1.0; Catastro, uso gratuito citándolo | sí |
| `mod/model/ba11/roca.dds`, `scripts/silencio/organos.py` | propios: textura dibujada y forma de los Órganos de Montoro. Seis fotos libres de Wikimedia Commons, solo miradas: ninguna va en el mod | propia | sí |
| `mod/model/ba11/*.mat` | propios; varios usan por su nombre texturas del juego base y de Iberia, sin copiarlas | GPL v2 |

El mod usa modelos del juego base y del DLC Iberia por su nombre, sin copiarlos. El `.scs` sí lleva dos sectores del mapa de Iberia modificados (son de SCS Software): se generan en cada PC a partir de su propio juego y no están en git.

## Programas
| Programa | Licencia | Uso |
|---|---|---|
| [TruckLib](https://github.com/sk-zk/TruckLib) 0.1.7 | GPL v2 | leer y escribir el mapa |
| [ConverterPIX](https://github.com/mwl4/ConverterPIX) | ver su repositorio | solo consulta: formato de los modelos |
| [xUnit](https://xunit.net) | Apache 2.0 | pruebas |
| DejaVu Sans Bold (incluida en matplotlib) | Bitstream Vera / DejaVu, libre | letra de los nombres del mapa (`road_ba11_*.dds`) |
| [map-docs](https://github.com/sk-zk/map-docs/wiki) | documentación, solo consulta | formato del mapa |
