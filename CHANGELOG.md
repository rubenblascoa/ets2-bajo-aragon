# Cambios

La versión está en `mod/manifest.sii`.

## 0.5.1 (2027-01-02), avance de la 0.6
- **Ruta del Silencio**: la A-1702 entera, de Gargallo a Cantavieja, con sus curvas y cuestas, el desvío a Majalinos, límites y carteles.
- Travesías de Gargallo, Ejulve, Villarluengo y Cantavieja, con la planta real de sus casas. Cantavieja, con entregas.
- **Órganos de Montoro**, modelo propio al borde de la carretera.
- **Mapa del juego**: las carreteras de Alcañiz, MotorLand, La Estanca, la Ruta y los pueblos, cada una de su color y con su nombre.
- La Estanca, reducida a 1:5 para dejar sitio a la N-211 y a la A-1702.

## 0.3.6 (2027-01-02)
- **MotorLand Aragón**, a tamaño real y conducible: pista de 5,3 km con sus variantes, pianos, parrilla y meta, boxes, gradas, paddock, centro médico, vallas, pasarelas y el anillo de rotondas. Se entra por la TE-V-1336, con carteles. Carga y descarga en el paddock y dos plazas para dormir.
- **La Estanca**, a tamaño real y al lado del circuito: el embalse, la presa, el camping, el Monumento al tambor y el camino que le da la vuelta entera.
- Alcañiz: estación de autobuses de la Avenida Maestrazgo, Hospital comarcal y Hospital nuevo con su forma; las casas de la ladera del castillo ya no cuelgan.
- Estatuas: el Tamborilero del teatro, la Mujer caminante, el Canto a la Vida y el Monumento al tambor de La Estanca.

## 0.3.5 (2027-01-01)
- Alcañiz, 189 señales más: límites de 30, 40 y 50, calles sin salida, aparcamientos y 40 flechas de dirección (Zaragoza, Teruel, Castellón, Caspe, centro, hospital, estación de autobuses, plaza de toros).
- El navegador marca el límite de cada calle, el mismo que la señal; antes, 50 en todas.

## 0.3.4 (2027-01-01)
- SuperCesta: el punto de ofertas de trabajo estaba pegado a un remolque que empujaba al camión. Movido a un sitio libre.

## 0.3.3 (2026-12-31)
- Puentes de Galán Bergua y de Santo Domingo: asfaltado el trozo de hierba que quedaba entre el puente y la calle, y la calle llega a la altura del tablero. Los demás puentes de la ciudad, repasados.
- Quitada la casa que estaba en medio del Camino de la Vía.
- Las rayas de los bordes ya no se cruzan donde se juntan la entrada y la salida de una rotonda.

## 0.3.2 (2026-12-31)
- Las calles de Alcañiz se conducen como la nacional: el suelo bajo las ruedas es asfalto (antes era tierra y vibraba el volante) y se ve el mismo asfalto que en la N-232.
- El hipermercado, los almacenes y otros locales grandes son naves, sin balcones de piso.

## 0.3.1 (2026-12-31)
- Servicios en su sitio real, sin probar todavía: 2 talleres, garaje comprable, aparcamiento de camiones y 3 empresas de carga más (4 con la almazara).
- Santa María la Mayor, Lonja, Ayuntamiento y castillo con su forma: arcos, portada, torres, cimborrio de tejas azules, galerías y banderas. Los altos son estimados, mirando fotos libres.
- Bloques de cinco plantas o más con balcones corridos y toldos, en crema, blanco y ladrillo. En las calles en cuesta ya no hay balcones a ras de acera.
- Laderas de tierra con el suelo «hillside eroded» del juego.
- Fuera los bordillos en zigzag entre dos calzadas pegadas (3.363 m²).

## 0.3.0 (2026-12-30)
- Alcañiz a tamaño real (1:1), en el suelo y unida a las carreteras de alrededor por 8 salidas: 2.645 edificios del Catastro, 330 cruces propios y todas sus calles, un 30 % más anchas (decisiones 027 a 030).
- Fachadas con ventanas, balcones, persianas, bajos comerciales y desgaste, con los materiales del juego (031). Los comercios y las gasolineras llevan su nombre real (032): 110 rótulos. La avenida Aragón es casi toda tiendas.
- 4 gasolineras, tres de ellas en la avenida Zaragoza, donde se puede repostar en los dos carriles.
- 6.700 objetos de calle: coches aparcados, farolas, contenedores, bancos, gente, señales, paradas.
- Las casas ya no se atraviesan. Fuera los árboles y el terreno que tapaban las calles.
- `.\ba11` monta también la ciudad. El validador conoce sus archivos.

## 0.2.9 (2026-12-29)
- Enlace con la autovía rehecho: 553 m que SCS dejó sin rematar y los 180 m propios llevan ahora líneas de borde, quitamiedos, farolas y arcenes en la bifurcación.
- Suelo sin huecos: de 57 bordes abiertos a 0. Comprobación nueva `huecos.py`, dentro de `ba11`.
- Cruces: las esquinas llevan acera donde la llevan sus calles.

## 0.2.8 (2026-12-29)
- Ficha del mod y documentación: proyecto personal (decisión 026). El mapa no cambia.

## 0.2.7 (2026-12-29)
- Los 12 finales provisionales avisan: calle sin salida desde el cruce y, en los largos, obras 70 m antes del corte.
- `ba11.ps1` hace a la vez los pasos que no dependen entre sí. `scripts/mirar.sh`: fotos de una lista de puntos en el juego de pruebas.

## 0.2.6 (2026-12-29)
- Vegetación con la separación que usa SCS en Iberia. Desde la 0.2.4 el matorral estaba más apretado de lo previsto y la ribera de la 0.2.5 bajaba a 33 FPS bajo el castillo; ahora ese punto da 55.
- El castillo, girado 25° para que apoye entero en su cerro: una esquina quedaba en el aire sobre la N-232a.
- Las casas bajas de segunda fila se dibujan desde menos lejos.

## 0.2.5 (2026-12-29)
- Río Guadalope alrededor de Alcañiz, con sus cinco puentes, el azud y chopos en las orillas.
- Mapa del juego: 25 nombres de calles, polígonos y entradas de Alcañiz, visibles al acercar el zoom y en el navegador (pedido por Rubén).
- Corregido: de lejos, el castillo flotaba en el cielo.
- Comprobaciones nuevas: `scripts/red/fondo.py` (cauce por debajo del agua) y, en el validador, caja de visibilidad y rótulos del mapa.

## 0.2.4 (2026-12-29)
- N-232 y demás carreteras: líneas de borde, arcén asfaltado en las nacionales, línea continua en curva, quitamiedos e hitos de arista.
- Paisaje de campos en vez de matorral seguido; tendidos, masías y pacas.
- Casco de Alcañiz: unos 650 edificios más, según Catastro; aceras y farolas en las avenidas; el castillo se ve al llegar.
- Corregido: explanadas que tapaban la N-232a y el paso inferior de la A-1409. `solapes.py` vigila ahora también nuestras carreteras.

## 0.2.3 (2026-12-29)
- Corregido: matorrales que atravesaban la calzada en el empalme de Zaragoza con la N-232 y en puntos de nuestra red. La vegetación del terreno ahora respeta todas las carreteras.
- Comprobación nueva y obligatoria: `scripts/red/matorral.py`. `solapes.py` sigue la curva real de cada carretera.

## 0.2.2 (2026-12-29)
- Corregido: quitados tres bloqueos de SCS (flechas y muro) en las rampas entre Zaragoza y la N-232, dos de ida y uno de vuelta. Solo estaba abierta la rampa de la Z-40. Lo encontró Rubén saliendo desde la ciudad.

## 0.2.1 (2026-12-29)
- Corregido: las losetas grandes de terreno pasaban por encima de 293 carreteras y cruces de SCS alrededor de la red, también en Zaragoza. Una cortaba la carretera y dejaba el coche parado; en otras se veían matorrales en el aire. Lo encontró Rubén conduciendo desde Zaragoza.
- Comprobación nueva y obligatoria (`scripts/red/solapes.py`): ningún terreno propio por encima de lo de SCS.

## 0.2.0 (2026-12-29)
- Tramo de muestra en la entrada de Alcañiz por la N-232a: 46 edificios situados con Catastro, aceras, farolas, pasos de cebra, mobiliario, muros y arbolado ([docs/etapa-4.md](docs/etapa-4.md)).
- Suelos y vegetación según el uso real del terreno, sin los cortes cuadrados de la 0.1.
- Carteles de rotonda propios y señales de entrada y fin de «ALCAÑIZ».
- Medidor de FPS y guía de estilo ([docs/guia-de-estilo.md](docs/guia-de-estilo.md)).

## 0.1.0 (2026-12-29)
- Red de 22,6 km de juego alrededor de Alcañiz: N-232, N-211, N-420, sus travesías y 13 vías más ([docs/carreteras.md](docs/carreteras.md)).
- 31 cruces, rotondas y accesos; un paso a distinto nivel; 12 finales cerrados.
- Relieve real del IGN en toda la zona.
- Una almazara con encargos (Casa Olivera, empresa del juego) y una gasolinera.
- Límites de velocidad reales con sus señales, comprobados por un script ([docs/velocidades.md](docs/velocidades.md)).
- Cabinas de radar en la N-232, km 128,95 y 137,82.
- Corregido: dos cierres del juego en el límite entre sectores y los muros invisibles que paraban el camión en la carretera.

## 0.0.3 (2026-12-29)
- La ciudad se llama "Alcañiz", sin "(prueba)".

## 0.0.2 (2026-12-28)
- Repositorio, comando único `ba11`, validador, comparador de registros y pruebas automáticas.
- El mismo código genera siempre el mismo fichero.
- Icono y descripción propios.

## 0.0.1 (2026-12-28), prueba de viabilidad
- Carretera continua de Zaragoza a Alcañiz por la N-232, a la escala del juego.
- Abierta la autovía que SCS cortaba al sureste de Zaragoza y apartadas tres montañas de fondo.
