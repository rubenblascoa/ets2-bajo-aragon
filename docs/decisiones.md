# Decisiones

## 001 - Alcance completo, sin recorte por plazo (2026-12-28)
- **Decisión (Rubén):** se mantiene el objetivo de hacer el proyecto completo. No hay fecha límite. Sustituye a las "2 semanas" del plan.
- **Alternativas:** recortar a Alcañiz; Alcañiz básico y un tramo corto de la A-1702.
- **Motivo:** el plazo de 2 semanas no era una fecha oficial.

## 002 - Un único territorio continuo (2026-12-28)
- **Decisión (Rubén):** todo a 1:1 y continuo, como en la realidad. Las carreteras entre pueblos se construyen enteras y se conduce de uno a otro sin saltos. El único enlace es el que une la zona con el mapa base.
- **Alternativa:** zonas separadas con enlaces.
- **Motivo:** debe ser igual que la realidad.
- **Consecuencia:** Alcañiz y la Ruta del Silencio quedan unidos por los 53 km hasta Gargallo.

## 003 - El folleto solo orienta (2026-12-28)
- **Decisión (Rubén):** el mapa aportado está incompleto y sirve para hacerse una idea. El ámbito real se saca de OSM e IGN: ver [ambito.md](ambito.md).
- **Nota:** es un folleto turístico de la Comarca, no el mapa de 2003 a 1:275.000 que cita el plan.

## 004 - Se construye a 1:1 y enlazado, como dice el plan (2026-12-28)
- **Decisión (Rubén):** la zona se hace a 1:1 y según el plan: zona propia enlazada con el mapa base. Si hace falta, la escala de tiempo se ajusta más adelante.
- **Alternativas:** mapa propio independiente a 1:1; mantener las dos versiones.
- **Motivo:** es lo que pide el plan. Las carreteras y el terreno se construyen igual en todos los casos, así que no cierra la puerta a un mapa propio.
- **Riesgo aceptado:** la escala de tiempo se guarda una vez por mapa (1:19 general, 1:3 en ciudades según los valores por defecto de TruckLib), así que el reloj puede ir acelerado en la zona. Sin documentar el efecto en GPS y pagos: se prueba en la etapa 0.

## 005 - Propuestas de la etapa 0, pendientes del OK de Rubén (2026-12-28)
- **Propuesta:** quedarse en 1.52 con TruckLib 0.1.7; zona en el Atlántico (Alcañiz en x = -132000, z = 36000); enlace por ferry con Valencia solo con definiciones; reloj sin decidir (ni áreas de ciudad ni `village_area` lo han frenado en las pruebas).
- **Alternativas:** actualizar el juego; situar la zona al sur (fuera de los límites del mapa mundial, también con ProMods); mapa independiente a escala 1.
- **Motivo:** ver [viabilidad.md](viabilidad.md).

## 006 - Zona 1:1 unida al mapa por todas sus carreteras (2026-12-28, decidido por Rubén)
- **Decisión:** se entra al Bajo Aragón desde su sitio real y por cada carretera real (N-232, N-211, N-420, A-226), como si fuera parte del mapa. Dentro todo sigue a 1:1 y continuo. Ver [enlaces.md](enlaces.md).
- **Motivo:** no tiene sentido llegar a la comarca por el océano. A 1:1 no cabe en su hueco: mide unos 48 x 80 km y el hueco unos 3 x 4 km.
- **Consecuencia:** el terreno se guarda lejos, en la zona libre de la 005, y se une con pasos. **El barco y el ferry de Valencia se quitan** (Rubén: no pintan nada). Se pierde la única entrada que no tocaba sectores: con ProMods hará falta el paquete de enlaces aparte.

## 007 - A la escala del juego y en su sitio, sin pasos (2026-12-28, decidido por Rubén)
- **Decisión:** el Bajo Aragón se adapta a la escala de ETS2 y se construye en su hueco real, con las carreteras unidas a las del juego. Sin ferris ni pasos. **Sustituye a la escala 1:1 de las decisiones 002, 004 y 006** y a la zona del Atlántico de la 005. Sigue en pie que sea un territorio único y continuo.
- **Motivo:** que sea parte del mapa y se conduzca seguido. A 1:1 no cabe en su sitio.
- **Escala:** 1:19,9 ajustada con siete ciudades de SCS (error de 25 a 1.352 m, así que es aproximada). Plano: [escala_juego.png](escala_juego.png).
- **Qué se pierde:** distancias reales. Alcañiz-Híjar pasa de 31,9 a 1,6 km; Alcañiz-Gargallo de 53,3 a 2,7 km. En los pueblos hay que elegir qué calles e hitos entran, y las curvas cerradas se suavizan.
- **Qué se gana:** el reloj, el GPS y el mapa mundial deberían funcionar como en el resto del juego (por probar).
- **Pendiente:** ProMods necesita versión propia, porque se modifican sectores existentes.

## 008 - Radares en su sitio real (2026-12-28, decidido por Rubén)
- **Decisión:** los radares fijos se colocan donde están en la realidad, con su sentido y su límite. Lista en [radares.md](radares.md).
- **Consecuencia:** con la escala 1:19,9 la posición se pasa sobre la carretera del juego. Dos radares separados 9 km quedan a unos 450 m.

## 009 - Repositorio y construcción (2026-12-28, etapa 1)
- **Licencia GPL v2** para el código. Motivo: el generador enlaza con TruckLib, que es GPL v2.
- **TruckLib desde NuGet, fijada en 0.1.7**, en vez de una copia local. Motivo: el repositorio se compila en otro PC y en GitHub Actions.
- **Los sectores se leen del juego en cada construcción** y no se guardan. Motivo: no puede haber archivos del juego en git.
- **Identificadores fijos**, calculados según qué es cada elemento y dónde está. Alternativa: los de TruckLib, al azar. Motivo: el mismo código da el mismo mod y las partidas no pierden la referencia entre versiones.
- **El validador solo juzga lo nuestro** y solo admite modelos del juego base y de Iberia. Motivo: es el requisito del mod.

## 010 - Alcance a la escala del juego (2026-12-29, aprobado por Rubén)
- **Decisión:** se sigue [plan-escala-juego.md](plan-escala-juego.md) y la gestión de datos de [datos-grandes.md](datos-grandes.md).
- **Motivo:** a 1:19,9 los pueblos no caben enteros y hay que elegir qué entra.

## 011 - Alrededores de Alcañiz obligatorios (2026-12-29, pedido por Rubén)
- **Decisión:** La Estanca, el circuito de MotorLand y el resto de los alrededores de Alcañiz tienen que estar en el mapa, no solo la ciudad.
- **Condición:** el circuito va con nombre ficticio y sin logotipos (regla 5). El trazado y los edificios sí se parecen al real.
- **Pendiente:** la lista exacta de lugares sale de la etapa 2, con su ficha y su versión.

## 012 - Todas las calles de Alcañiz (2026-12-29, requisito obligatorio de Rubén)
- **Decisión:** entran todas las calles de Alcañiz, también las secundarias. Lista: [calles_alcaniz.csv](calles_alcaniz.csv).
- **Consecuencia (aprobada el 2026-12-29):** el casco va a 1:2 y el ensanche se reparte alrededor. Alternativas: 1:1 (se traga los pueblos vecinos) y 1:3 (no hay fondo para las casas).
- **Anula** la idea de no construir las calles que no caben ([plan-escala-juego.md](plan-escala-juego.md)).

## 013 - Todos los pueblos de paso, como son (2026-12-29, requisito mínimo de Rubén)
- **Decisión:** entra todo pueblo que cruce una carretera del mod, parecido al real, también fuera de la comarca. Lista: [pueblos.csv](pueblos.csv).
- **Límite:** el largo de la travesía se reduce, porque a 1:19,9 no hay sitio entre pueblos (aprobado el 2026-12-29).

## 014 - Señales que no caben (2026-12-29, aplicada con el permiso general de la 015; Rubén puede cambiarla)
- **Problema:** el encargo de la 2B cuenta con el 1:1, pero el mapa va a 1:19,9 fuera de Alcañiz (007) y no caben todas.
- **Propuesta:** todas las A en su orden real; las iguales y seguidas se juntan en una, apuntadas como "agrupado". Separación mínima de 40 m de juego. Detalle: [etapa-2b.md](etapa-2b.md).

## 015 - Trabajo seguido, sin esperar aprobaciones (2026-12-29, decidido por Rubén)
- **Decisión:** Rubén pasa los encargos de las etapas 3 a 15 y manda seguir de una a otra sin pedir permiso.
- **Consecuencia:** lo que el encargo deja a su elección lo decide Claude, se apunta aquí con el motivo y Rubén lo puede cambiar. Lo que solo puede hacer Rubén (conducir, fotos, comparar con la realidad) queda como **pendiente de Rubén** y no se da por aprobado.
- **Sigue igual:** no tocar la instalación del juego ni sus partidas, no hacer nada público, no usar marcas reales.
- **1:1:** los encargos hablan de 1:1, pero se escribieron antes de la decisión 007. Se mantiene la escala del juego.

## 016 - Vídeos de YouTube como fuente del inventario (2026-12-29, pedido por Rubén)
- **Decisión:** las señales se sacan mirando vídeos de otras personas en vez de grabarlos Rubén.
- **Condición:** solo se miran. No se descargan ni se usan sus imágenes. Solo cuenta como verificada la señal que sale en vídeos de dos autores distintos.

## 017 - Carreteras de la v0.1 (2026-12-29, aplicada con el permiso de la 015; Rubén puede cambiarla)
- **Decisión:** la v0.1 lleva la red de Alcañiz y Castelserás; el resto de la comarca entra en versiones siguientes. Lista y motivos en [carreteras.md](carreteras.md).
- **Simplificado:** dos rotondas pasan a cruce, un enlace a distinto nivel pasa a T, y la gasolinera se mueve unos 200 m de juego. Motivo: las piezas del DLC no caben más juntas.
- **Almazara en Las Horcas:** es la empresa del DLC Casa Olivera, ficticia. Motivo: el aceite es propio de la zona y ya tiene mercancías de entrada y salida.

## 018 - Límites y radares (2026-12-29, aplicada con el permiso de la 015; Rubén puede cambiarla)
- **Límites:** manda la señal vista; si no, OSM; si no, la norma. Donde OSM dice 100 se usa 90, que es el máximo legal desde 2019 sin separación física.
- **Radares:** multan a partir de 87 km/h, 80 del juego más 7 de margen.
- **Pruebas:** solo en modo `-preview`. El modo normal abre la partida real de Rubén desde la nube de Steam.

## 019 - Tramo de muestra (2026-12-29, aplicada con el permiso de la 015; Rubén puede cambiarla)
- **Decisión:** el tramo de la etapa 4 es la entrada por la N-232a, de la gasolinera a la rotonda de la N-211a (unos 560 m de juego).
- **Motivo:** tiene el castillo de frente y reúne naves, casas, farolas y rotonda; lo que se aprenda sirve para el resto. Alternativas: A-1409 y TE-V-7032 ([etapa-4-notas.md](etapa-4-notas.md)).

## 020 - Cruces propios para las calles de Alcañiz (2026-12-29, decidida por Claude según la 015; pendiente del visto bueno de Rubén)
- **Problema:** Alcañiz tiene 43,1 km de calles y unos 450 cruces. A 1:2, la mitad de los tramos entre cruces mide menos de 20 m de juego. Con las piezas de SCS hacen falta unos 62 m entre cruce y cruce: así no caben todas las calles (decisión 012).
- **Decisión:** fabricar piezas de cruce propias, hechas a la medida de cada cruce. Donde dos cruces estén casi pegados, una sola pieza para los dos.
- **Comprobado:** `src/generador/Descriptor.cs` escribe descriptores con el mismo contenido que las 2714 piezas del juego base e Iberia (`ba11 descriptores`). Una pieza clonada carga en el juego aislado sin errores propios y el camión cruza por sus tres brazos.
- **Sin comprobar:** una malla nueva, no copiada; el tráfico y el GPS por dentro de una pieza propia; y qué pasa con cientos de ellas en FPS.
- **Camiones y coches:** cada carril de una pieza dice qué vehículos admite (`SmallVehicles`, `LargeVehicles`, `AllVehicles`), y SCS lo usa. Falta ver si el tráfico lo respeta en una calle entera.
- **Alternativas:** 1) piezas de SCS en las calles principales y las demás como carretera sin cruce: se conducen, pero sin GPS ni tráfico; 2) subir la escala del casco: ocupa el sitio de los pueblos vecinos.

## 021 - Paisaje donde no hay dato (2026-12-29, aplicada con el permiso de la 015; Rubén puede cambiarla)
- **Decisión:** donde OpenStreetMap no dice qué hay, se ponen parcelas inventadas de rastrojo, labrado, pasto, olivar y matorral, en vez de matorral seguido. Tendidos, masías, ruinas y pacas están en sitios inventados: existen en la zona, pero no en ese punto.
- **Motivo:** en la prueba de la v0.2, la N-232 era un pasillo de arbustos iguales.

## 022 - Casas del casco de Alcañiz (2026-12-29, aplicada con el permiso de la 015; Rubén puede cambiarla)
- **Decisión:** hileras de casas a los lados de las calles reales, con las plantas y el uso del edificio de Catastro de ese punto (`scripts/tramo/casco.py`). A 1:2 y con edificios a tamaño real cabe uno de cada cuatro.
- **Casco viejo:** los callejones quedan más juntos que el fondo de una casa. Solo guardan sitio las calles largas. **Choca con la 012** (todas las calles) y habrá que resolverlo al abrirlas.
- **Castillo:** 9 m más alto que a escala y 9 m al este de su sitio, para que se vea al llegar y quepa la ladera hasta la N-232a. Desde la 0.2.6 va además girado 25°, para que apoye entero en el cerro.

## 023 - Etapa 5B, perfeccionar con imágenes reales (2026-12-29, pedida por Rubén)
- **Decisión:** etapa nueva entre la 5 y la 6, sitio por sitio y empezando por la entrada de Alcañiz. Texto en [encargos.md](encargos.md).

## 024 - Nombres de Alcañiz en el mapa del juego (2026-12-29, pedida por Rubén)
- **Decisión:** calles principales, polígonos, castillo, río y las cuatro entradas salen con su nombre en el mapa y en el navegador. Lista editable: `data/nombres_mapa.csv`.
- **Límite del juego:** cada rótulo se dibuja en un cuadrado fijo de unos 37 píxeles. Por eso van en dos o tres líneas, abreviados, y se esconden al alejar el zoom. Cambiar ese tamaño obligaría a sustituir `map_data.sii`, que afecta a toda Europa y chocaría con ProMods.

## 025 - Río Guadalope (2026-12-29, aplicada con el permiso de la 015; Rubén puede cambiarla)
- **Decisión:** el río sigue su trazado real, movido lo justo para cruzar las carreteras solo en sus cinco puentes. Agua marrón, la que SCS usa en los ríos de esta zona.
- **Simplificado:** dos láminas de agua planas con un azud, porque el juego solo admite tres alturas de agua a la vez. Los dos extremos están cortados y tapados con arbolado. Los puentes son todos del mismo modelo; los reales quedan para la 5B.

## 026 - Proyecto personal (2026-12-29, decisión de Rubén)
- **Decisión:** es un proyecto personal, sin fecha límite ni entrega académica. Se quitan del plan y de los encargos las tareas que dependían de ella.
- **No cambia:** el alcance, las etapas ni el estándar de calidad.

## 027 - Alcañiz, réplica real (2026-12-29)
- **Decisión (Rubén):** la ciudad se calca de la realidad, con un mínimo del 95 % de parecido.
- **Decisión (Rubén, mismo día):** casco a tamaño real (1:1) en vez de 1:2; las carreteras de alrededor se acortan lo justo para que quepa. Cabe: unos 1.200 m de radio y lo más cercano de SCS está a 2.180 m. A 1:2 solo entra una de cada dos o tres casas.
- **Cómo:** un modelo propio por edificio, con la planta y las plantas del Catastro y el color y los huecos vistos en su foto oficial de fachada. Calles, pasos, stops y monumentos, de OpenStreetMap. Google, solo para mirar.
- **Fotos de fachada:** la licencia INSPIRE del Catastro (v1.0, 2016) autoriza parcelas, direcciones y edificios si se transforman; no nombra las fotos. Se usan solo para mirar colores, huecos y forma. No se guardan en el proyecto ni van como textura.
- **Parques (Rubén):** entran todos, La Glorieta la primera. Hay 14 zonas de parque en OSM, 7 con nombre.
- **Orden:** 1.º Plaza Constitución y paseo Andrade; 2.º casco antiguo; 3.º avenida Aragón y ensanche; 4.º entrada de Zaragoza y hospital nuevo. Láminas: `docs/esquemas/16` a `22`.
- **Hospital nuevo:** su avenida de doble calzada sí está en OSM. El edificio no está en el Catastro: planta de OSM, altura por comprobar.
- **Por comprobar:** `0589811YL4408N` sale con 22 plantas en 36 m² (errata probable); alturas de Santa María, plaza de toros y mástil de la bandera.
- **Visto bueno de Rubén a las láminas 16 a 22 (2026-12-29):** «está muy bien así». Es sobre la simulación, no sobre el juego.
- **Pendiente:** probar un modelo propio en el juego y medir FPS.

## 028 - Cómo se calca la ciudad (2026-12-29, decidida por Claude según la 015; pendiente del visto bueno de Rubén)
- **Edificios:** un modelo propio por manzana (519 modelos, 2.629 edificios del Catastro). De cerca, ventanas hundidas y balcones; a partir de 160 m, versión sencilla. `scripts/replica/fabrica.py`.
- **Suelo:** malla propia con el ancho real de cada calle, bordillo, acera, césped y pintura. `scripts/replica/suelo_real.py`. Sustituye a los cruces por piezas de la 020 en lo que se ve.
- **GPS y tráfico:** carreteras invisibles del propio juego (`blke40` y otras) debajo del suelo propio. SCS las usa más de mil veces en su mapa.
- **Ruedas:** las sostiene el terreno del juego, con la misma forma que la malla.
- **Comprobado (carga sin errores nuevos en game.log.txt):** la ciudad entera, flotando sobre su sitio en el juego aislado. FPS medios: plaza Constitución 60, ciudad desde el aire 60, avenida Aragón 55, casco desde el aire 51. Sin tráfico, árboles ni señales. La calle Mayor quedó sin medir.
- **Sin comprobar:** conducir por ella, el GPS y el tráfico; de noche; y Rubén no la ha visto.
- **Se ve mal:** agujeros donde falta terreno (de momento flota) y césped donde no toca en calles del casco.
- **Límites:** ventanas, puertas y colores son reales solo en las fachadas miradas una a una (unas 20); en las demás son verosímiles, no copiados. Solo hay 32 stops y 128 pasos en OpenStreetMap: faltan muchos.
- **Foto de la prueba:** `docs/pruebas/ciudad-1a1-en-juego.jpg` (juego aislado, ciudad flotando).
- **Encaje calculado, sin aplicar** (`scripts/replica/ensayo_encaje.py`): 1:1 hasta 1.300 m del centro; lo de fuera se acorta hasta los 2.400 m. La ciudad va girada 13,88° (error máximo 7 cm). El cruce más cercano a algo de SCS queda a 889 m. Hay que separar a mano la gasolinera y el polígono norte (57 m).
- **Falta, por orden:** 1) aplicar el encaje a la red de fuera; 2) terreno de la ciudad que sostenga las ruedas; 3) carreteras invisibles y unos 450 cruces propios para GPS y tráfico; 4) árboles, señales, farolas, bandera y parques; 5) quitar el casco 1:2 e instalar.

## 029 - Calles de Alcañiz más anchas que las reales (2026-12-29, pedida por Rubén)
«Haz las carreteras de Alcañiz más anchas». Las calzadas van un 30 % más anchas que las reales, solo donde caben dejando 1,5 m hasta las casas; las rotondas y los caminos siguen igual. Es la única medida de la ciudad que se aparta a propósito del 1:1 de la 027. Se cambia con `ANCHA` en `scripts/replica/escena.py`.

## 030 - La ciudad a tamaño real se alarga por la avenida Zaragoza (2026-12-30, decidida por Claude según la 015; pendiente del visto bueno de Rubén)
Rubén avisa de que la gasolinera va integrada en la avenida Zaragoza. La de verdad está junto a la rotonda, a 1.730 m del centro, y la ciudad acababa a 1.300 m. El 1:1 se alarga por la avenida hasta pasar su segunda rotonda (2.370 m, donde acaban los datos de altura); la nacional se recoloca al oeste, como en la realidad, y desaparecen las piezas sueltas `poligono_norte` y `gasolinera`.

## 031 - Alcañiz más real, no una maqueta (2026-12-30, pedida por Rubén)
«Haz que la ciudad sea más real, no una réplica; fíjate en la ciudad más real y recreada del juego […] que parece una maqueta». Se mantienen la planta, las calles y las alturas reales (027); los materiales, el desgaste y todo lo que llena la calle (coches aparcados, farolas, señales, contenedores, terrazas, vallas, cables) pasan a hacerse como en las mejores ciudades de Iberia del juego base, con sus propios objetos y su misma densidad, medida.

## 032 - Comercios con su nombre real (2026-12-30, pedida por Rubén)
«Intenta recrear hasta las tiendas». Al proponer nombres parecidos pero inventados: «nono los reales». Cada comercio, bar, banco y gasolinera que se conozca lleva en su fachada el nombre real. Sustituye a la regla 5 en esto. Los rótulos se dibujan desde cero, con letra libre y un color parecido; no se copia ni se descarga ningún logo. El mod es privado: **si algún día se publica, hay que volver a nombres inventados**. Los sitios salen de OpenStreetMap (`data/tiendas_alcaniz.csv`), que no los tiene todos: los que falten los puede decir Rubén.

## 033 - La avenida Aragón, casi toda tiendas (2026-12-30, pedida por Rubén)
«La avenida Aragón no es así, es todo tiendas casi, mira fotos». Todos los bajos que dan a la avenida son escaparates; 39 comercios van con su nombre en su portal. Los nombres salen de directorios de comercios y los portales, de CartoCiudad (IGN, CC BY 4.0). **Dudas para Rubén:** cuáles han cerrado, cuáles faltan y si Ibercaja está en el 26. Las fotos no se han podido mirar: el navegador no estaba conectado.

## 034 - Sin etapa 5B: de la 5 a la 6 (2026-12-31, pedida por Rubén)
Tras probar la v0.3.2: «esta perfe la cuidad» y «cuando termines todo esto la 5b no hace faltas esta increible haz directamente la etapa 6». Se cierra lo pendiente de la etapa 5 y se pasa a la Ruta del Silencio (A-1702). Sustituye a la 023. Los fallos que Rubén encuentre en Alcañiz se siguen corrigiendo.

## 035 - Repositorio público (2027-01-01, pedida por Rubén)
«No pasa nada, no borres, ponlo público con el nuevo readme». Se publica con todo su historial, avisado antes de tres cosas: el folleto de la Comarca (derechos de terceros), el correo de los commits y los comercios con su nombre real. Los nombres reales se quedan: cambia lo que decía la 032 para el caso de publicarse. El mod montado (`.scs`) no se publica, porque lleva sectores de SCS.

## 036 - El circuito, a tamaño real (2027-01-02, decidida por Claude según la 015; pendiente del visto bueno de Rubén)
La 007 dejaba todo lo de fuera de Alcañiz a la escala del juego (1:19,9). A esa escala la pista de 5,4 km se quedaría en unos 270 m y no se podría conducir. Al oeste hay un hueco libre de sobra, así que el circuito va 1:1 y con su orientación real, a 140 m o más de cualquier elemento de SCS y de nuestras carreteras (medido sobre el trazado de OpenStreetMap, sin contar todavía gradas ni edificios). **Lo que no es exacto:** en la realidad está a unos 6,7 km al oeste-noroeste del centro y en el juego queda a unos 3,2 km al oeste, porque más al noroeste está la autovía de SCS. Nombre real (037). La Estanca irá al sur, como en la realidad. Posición: `data/circuito.json`. **Estado (2027-01-02): geometría hecha en `scripts/circuito/geometria.py` y comparada con la ortofoto (5.314 m de pista; oficial, 5.344; desnivel 50,1 m); sin meter en el mod.** **Metido en la v0.3.6 (2027-01-02):** pista, boxes, gradas, paddock, vallas, anillo y entrada desde la TE-V-1336; carga sin errores propios y se ha mirado en el juego aislado; Rubén no lo ha probado.

Lo que no es como en la realidad, y por qué:
- **Altura:** todo el circuito baja 36 m, para empalmar con las carreteras de fuera.
- **Túnel bajo la pista:** el vial cruza a nivel. Bajarlo daba cuestas del 30 %.
- **Fuera del mod:** la segunda rotonda, el parque tecnológico, el karting y el motocross. Su sitio lo ocupan nuestras TE-V-1336 y N-211.
- **TE-V-7033:** acaba en las rotondas del anillo.
- **Entrada:** por un ramal propio desde la TE-V-1336, no por el acceso real.
- **Estimado, sin medir:** alturas de edificios y gradas, colores y diseño de los rótulos.
- **Sin tráfico en la pista.** En el paddock hay una empresa de carga (`tradeaux`, del juego) y dos plazas para dormir, puestas para que el sitio sirva en el juego.

## 037 - MotorLand Aragón, con su nombre real y recreado como es (2027-01-02, pedida por Rubén)
«Tienes que recrearlo perfectamente […] el circuito tiene que tener su nombre real». Sustituye a la condición de la 011 (nombre ficticio). Trazado, desniveles, boxes, torre, gradas, paddock, karting y accesos, como los reales. Los rótulos se dibujan desde cero, como los de los comercios (032): el nombre va en letra propia y no se meten en el mod archivos de logos ni fotos ajenas.

## 038 - La Estanca, a tamaño real y pegada a MotorLand (2027-01-02, decidida por Claude según la 015; pendiente del visto bueno de Rubén)
**Sustituida por la 041 en el tamaño:** La Estanca ya no va a 1:1.
Cabe a 1:1 justo al sur del circuito, con la misma posición entre los dos que en la realidad: SCS no tiene nada ahí y nuestras carreteras pasan a más de 50 m. Usa el mismo recinto y los mismos programas que el circuito (`scripts/circuito`). Lámina a 342 m (MDT05) y 136,7 ha según el contorno de OpenStreetMap. Lleva la presa, el camping, La Perca, los dos observatorios de aves, la CHE-0904 y el camino que rodea todo el embalse.

Lo que no es como en la realidad, y por qué:
- **Entrada:** la carretera real sigue al este y choca con nuestra A-1408. Se baja desde la rotonda sur de MotorLand por una pista de tierra que se ve en la ortofoto; su enlace con la rotonda es inventado (unos 160 m).
- **N-232:** en la realidad pasa por el sur del embalse; aquí no, porque nuestra N-232 va a la escala del juego. Los dos caminos que salían a ella están cortados.
- **Caminos de tierra:** se ven de tierra, pero ruedan como asfalto, para que no vibre el volante.
- **Estimado, sin medir:** fondo del embalse, alto de la presa sobre el agua, alturas de edificios y rótulos.

## 039 - Pasos elevados pintados, sin resalto (2027-01-02, decidida por Claude según la 015; pendiente del visto bueno de Rubén)
Los pasos de peatones elevados del paseo Andrade se quedan a ras de calle. No hay datos libres de cuáles lo son ni de su altura, y un resalto haría vibrar el volante, lo que Rubén pidió quitar el 2026-12-31. Si Rubén dice cuáles son, se pueden poner.

## 040 - Calles de Alcañiz a las que no se puede llegar (2027-01-02, decidida por Claude según la 015; pendiente del visto bueno de Rubén)
Hay 10 trozos de red sueltos. Siete quedan junto al borde de la ciudad: son caminos cuyo enlace cae fuera, y el camino de la Estanca, que solo enlaza por una pista de servicio. Los otros tres (90 m) son de la calle de los Toros y del pasaje Belmonte: en la realidad se entra por **pasadizos bajo los edificios** y aquí las casas son macizas. Están dibujados, pero sin acceso. Abrir los pasadizos queda como mejora posible.

## 041 - La Estanca reducida y la Ruta del Silencio en su sitio (2027-01-02, Rubén: «La estanca la puedes escalar para q todo entre bien en su sitio»)
A tamaño real, La Estanca tapaba el sitio de la N-211 y de la A-1702. Ahora el embalse va a **1:5**, con su forma, entre MotorLand y la N-211, y tiene otra entrada desde la N-211, como en la realidad. Las casas del camping y la presa siguen a tamaño real; el agua y los caminos, no.
Del resto, decidido por Claude según la 015 y pendiente del visto bueno de Rubén:
- **Trazado:** la A-1702 entera, de Gargallo a Cantavieja, a 1:19,9 (2,25 km de juego). Va corrida 57 m al este y 324 m al sur para no pisar MotorLand, que está a tamaño real. El encargo pedía 1:1, pero la escala de fuera de Alcañiz la fija la 007.
- **Curvas:** radio mínimo de 30 m; las reales, reducidas a esa escala, no se podrían tomar con ningún vehículo.
- **Cuestas:** hasta el 9 %. La forma del perfil se parece a la real, pero los desniveles cortos se suavizan.
- **Pueblos:** las casas van a tamaño real, así que de cada travesía entra el trozo con más casas (130 a 170 m), no el pueblo entero.
- **Órganos de Montoro:** modelo propio de unos 50 m de alto. Los reales pasan de 200 m, que a escala serían 10 y no se reconocerían.
- **Majalinos:** la A-2403 sale de Ejulve y está cortada a los 190 m.

## 042 - Cada zona, de un color en el mapa (2027-01-02, Rubén: «En el mapa pinta o algo cada zona» y «Así no, pinta las carreteras solo del color»)
En el mapa y en el navegador, las carreteras de cada zona van de un color, con su nombre al lado: Alcañiz naranja, MotorLand rojo, La Estanca azul, la Ruta del Silencio verde y los pueblos rosa. Las carreteras de paso (N-232, N-211...) siguen en gris. Primero se probó con manchas de color y Rubén las descartó.
- El juego no deja elegir el color de una carretera: encima va una cinta de color, un cuadrilátero por tramo recto. Las formas que no son convexas las rellena por dentro.
- Los nombres se dibujan igual, letra a letra, para que crezcan con el zoom. El mapa del juego va girado unos 11° respecto a sus coordenadas y los nombres lo compensan.
- Los colores se añaden al final de la lista de `def/map_data.sii`. Ese archivo se copia del juego al montar y no va a git. **Riesgo:** si otro mod trae el suyo (ProMods, por ejemplo), gana el de más prioridad y los colores pueden no salir.
Lo hacen `scripts/red/zonas.py` y `Zona.Manchas`.
