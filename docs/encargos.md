# Encargos de las etapas 3 a 15 (texto de Rubén, 2026-12-29)

Donde dice 1:1 vale la escala del juego (decisiones 007 y 015).

## ETAPA 3: CARRETERAS PRINCIPALES (v0.1)
El plano está aprobado. Objetivo: poder conducir y hacer una entrega. Aquí
importa que funcione, no que sea bonito.
TAREAS, EN ESTE ORDEN
1. N-232 a 1:1, unos 5 km a cada lado de Alcañiz, con el enlace desde el mapa
 base funcionando en los dos sentidos.
2. Prueba mía. No sigas hasta que confirme que se circula.
3. N-211 a 1:1, unos 5 km hacia Caspe y 5 km hacia Calanda. El resto, en la Etapa 7.
4. Cruces, rotondas y accesos a Alcañiz con su geometría real.
 Después, todas las carreteras secundarias, locales y caminos asfaltados de la
 zona, conectados entre sí. Saca la lista de OpenStreetMap, contrástala con el
 mapa de 2003 y enséñamela antes de construir. No te dejes ninguna sin avisar.
5. Final limpio en cada extremo: conexión real o corte creíble, nunca una
 carretera que acaba en el vacío.
6. Relieve básico a partir de las elevaciones, sin escalones ni huecos.
7. Ciudad de Alcañiz en el mapa y el GPS, una empresa con cargas de entrada y
 salida, y una gasolinera.
8. Ancho, arcén y líneas según la vía real.
9. VELOCIDAD DE CADA VÍA, tramo a tramo:
 - La señal, el límite que aplica el juego, el que muestra el GPS y el que
 respeta el tráfico tienen que coincidir y cambiar en el mismo punto.
 - Orden de fuentes: señal real del inventario, OpenStreetMap y, si no hay
 dato, el límite general de la norma española vigente. Verifícala.
 - Ten en cuenta que camión y coche pueden tener límites distintos, y la
 entrada y salida de pueblo, curvas, travesías, zonas 30 y 20, y obras.
 - Radares fijos y multas donde existan de verdad, si el juego lo permite.
 - Script que liste cada tramo con su límite real y el del juego, y marque
 las diferencias. Objetivo: cero.
CUIDADO CON
- Pendientes y radios de curva asumibles para un camión con remolque.
- Cruces: usa prefabs del juego. Si uno no encaja, dímelo y dame los pasos para
 hacerlo en el editor.
- Recalcular el mapa en el editor después de cada cambio, si hace falta.
HECHO CUANDO: entro desde el mapa base, completo una entrega en Alcañiz con ruta GPS, pasa
tráfico, las secundarias de la lista están abiertas, los límites coinciden y no
hay errores nuevos en el log. Publica v0.1 en el repo privado.

## ETAPA 4: TRAMO DE MUESTRA CON CALIDAD FINAL (v0.2)
v0.1 está aprobada. Haz UN solo tramo de unos 500 m de juego en la entrada a
Alcañiz, con el castillo al fondo. Será el listón de calidad de todo el mod.
TAREAS
1. Propón 2 o 3 tramos candidatos con sus pros y contras. Elijo yo.
2. Relieve fino, cunetas, taludes y bordes de asfalto sin cortes bruscos.
3. Calzada con desgaste, líneas, parches y arcén creíbles.
4. Señales correctas: destinos, número de carretera y punto kilométrico.
5. Vegetación de la zona: olivar, secano, pinar o ribera según toque. Variada y
 sin patrones repetidos.
6. Edificios, farolas, quitamiedos, postes, muros y vallas donde los haya.
7. Silueta del castillo y la colina a lo lejos, con un modelo sencillo.
8. Iluminación nocturna.
MÉTODO
Dame puntos de cámara concretos. Yo te paso captura del juego y foto real. Tú
haces una lista de diferencias ordenada por impacto visual, corriges las tres
primeras y repetimos. Mide los FPS antes y después.
ENTREGABLE: docs/guia-de-estilo.md con densidades, assets, materiales, ajustes
y errores que evitar, para repetir esta calidad en el resto.
HECHO CUANDO: digo que se parece de verdad. Hasta entonces no se amplía nada.

## ETAPA 5: ALCAÑIZ Y SERVICIOS (v0.3 a v0.5)
Aplica docs/guia-de-estilo.md. Son tres versiones: para al final de cada una.
v0.3 BASE DEL PUEBLO
- Río Guadalope, puentes, colina y relieve urbano.
- Todas las calles abiertas al tráfico, con su ancho, sentido y pendiente
 reales. Si un camión no cabe, no se ensancha: se señaliza como en la realidad
 y el GPS y las entregas la evitan, pero sigue abierta para coches:
 a) Tráfico: circulan turismos y furgonetas, no camiones ni autobuses. Averigua
 cómo limitar el tipo de vehículo por calle y dime si el motor no lo permite.
 b) Jugador: si conduzco un coche, entro y recorro la calle entera. Colisiones
 ajustadas a fachadas, bordillos y bolardos reales, sin barreras invisibles.
 c) Al camión lo para el espacio real, no un bloqueo artificial.
- Prueba de cada calle estrecha: un coche la recorre en su sentido sin atascarse
 y el tráfico no se queda bloqueado. Dime qué coche o mod de coche compatible
 con mi versión puedo usar para probarlo, y pregúntame antes de instalarlo.
- Las calles peatonales se cierran con bolardos o señales solo si es así en la
 realidad. Los caminos de tierra, solo si están en el inventario.
- Volúmenes de los edificios, sin detalle, para validar proporciones.
v0.4 HITOS Y CASCO URBANO
- Un hito cada vez: castillo, ex-colegiata y plaza de España.
- Pasos por hito: volumen, mi revisión, detalle, texturas, mi revisión, LOD,
 colisión y luz nocturna.
- Casco urbano edificio por edificio, barrio a barrio, con planta, altura, color
 y tejado reales. Para tras el primer barrio y dime horas y FPS antes de seguir.
- Comparativa foto y captura de cada hito.
v0.5 SERVICIOS
- Taller en Alcañiz donde se repare el camión de verdad, no un decorado.
 Prepara otro para Calanda o Alcorisa.
- Gasolineras en la N-232 y la N-211, y zonas de descanso.
- Garaje comprable en Alcañiz, con sitio para maniobrar.
- Aparcamiento de camiones y paradas de bus. Las paradas, funcionales solo si el
 juego y mis DLC lo permiten.
- Polígonos con al menos 4 empresas y cargas propias de la zona: aceite,
 cereal, porcino, cerámica o materiales de construcción. Verifica cuáles
 tienen sentido.
- Circuito genérico a las afueras, con entrega y sin marcas reales.
- Todo con su icono en el mapa y el GPS.
- Ubicaciones reales solo si las verificas. Si no, márcalas como ficticias.
PRUEBAS: reparar, repostar, dormir, comprar el garaje, recoger y entregar en
cada empresa con remolque largo, y conducir de noche y con lluvia.
HECHO CUANDO: pasan todas las pruebas y apruebo las comparativas.
Con esto queda cubierto el mínimo del TFG.

## ETAPA 5B: PERFECCIONAR SITIO POR SITIO CON IMÁGENES REALES
Pedida por Rubén el 2026-12-29. Texto redactado por Claude a partir de su mensaje.
Un sitio cada vez, empezando por la entrada de Alcañiz. No se pasa al
siguiente hasta comparar imagen real y captura.
DE DÓNDE SALEN LAS IMÁGENES
- Fotos de Rubén: lo mejor. Valen para colores y para texturas. Van en
 referencias/fotos/<sitio>/.
- Vídeos de YouTube y fotos libres: para completar. Cada una, con su origen y
 su licencia. Solo se hacen texturas con las que lo permitan.
- Google Maps y Street View: solo para mirar dudas, sin copiar nada.
ORDEN
1. Entrada por la N-232a, de la rotonda oeste a la de la N-211a.
2. Castillo y su cerro.
3. Plaza de España, Lonja y Santa María.
4. Puentes y río Guadalope.
5. Avenida Aragón, Galán Bergua y Ronda Belchite.
6. Variante de la N-232 y sus rotondas.
7. El resto: polígonos, La Estanca, circuito, y después cada pueblo.
EN CADA SITIO
- Reunir imágenes y anotar qué lo hace reconocible: color, altura, tejado,
 carteles, árboles, muros y farolas.
- Cambiar los modelos y colores que no se parezcan. Modelo a medida solo para
 los edificios que identifican el sitio.
- Comparativa: imagen real y captura desde el mismo punto.
- Comprobar FPS y conducirlo entero en los dos sentidos.
LÍMITE: donde haya modelo a medida, o uno del juego que se pueda ajustar, colores
y detalles se acercan mucho. En las casas normales es un parecido, no una copia.
SIN FOTOS DE RUBÉN se avanza con lo demás y el sitio queda «pendiente de fotos».
HECHO CUANDO: Rubén reconoce cada sitio y aprueba su comparativa.

## ETAPA 6: RUTA DEL SILENCIO, A-1702 (v0.6)
Recorrido: cruce con la N-211 en Gargallo - Ejulve - Villarluengo -
Cantavieja.
Verifica trazado, longitud, altitudes y puntos de interés. Si no da tiempo
entera,
prioriza Ejulve - Villarluengo y propón un final creíble.
TAREAS
1. Trazado a 1:1, curva por curva. Hasta que la N-211 llegue a Gargallo, se
entra por un enlace propio.
2. Relieve desde las elevaciones del IGN. Gráfica del perfil de altitud real
 frente al del juego.
3. Prueba de paso con remolque ANTES de decorar. Si una curva no se puede
tomar,
 no la ensanches: conserva la medida real, limita esa ruta a camión sin
 remolque o remolque corto, y anótalo.
4. Órganos de Montoro: modelo propio en Blender desde LiDAR y fotos mías. Es
el
 hito principal. Mismos pasos de revisión que en Alcañiz.
5. Puerto de Majalinos, cortados del Guadalope, miradores y travesía de
 Villarluengo.
6. Calzada estrecha, quitamiedos, taludes de roca, pinar y señalización real.
7. Poco tráfico y sonido ambiente suave: viento, agua y pájaros.
8. Apartaderos para parar y una entrega en Villarluengo o Cantavieja.
9. Al menos dos cámaras panorámicas, si el formato lo permite.
CUIDADO CON: distancia de dibujado de las montañas, huecos en el terreno,
roca
con textura estirada y caída de FPS.
HECHO CUANDO: la recorro entera en coche y en camión, sin huecos, y apruebo
la
comparativa de los Órganos de Montoro y de al menos 4 puntos más.

## ETAPA 7: PUEBLOS (v0.7)
Antes de empezar, dime cuántas horas llevamos, cuántas quedan y qué pueblos
caben con ese tiempo. Decido yo.
ORDEN
0. Resto del término de Alcañiz: Valmuel, Puigmoreno y todas sus carreteras
1. Calanda 2. Alcorisa 3. Valdealgorfa 4. Castelserás
5. Mas de las Matas
POR CADA PUEBLO
- Inventario previo de señales, velocidades, edificios y calles.
- Todas las calles asfaltadas abiertas a 1:1, con tráfico y las mismas reglas
de
 calles estrechas que en Alcañiz.
- Hitos verificados: iglesia, ayuntamiento y lo más reconocible.
- Carteles de entrada y salida, edificios de la zona y vegetación.
- Nombre en el mapa y una empresa si hay sitio.
- Comparativa de foto y captura. Para y espera mi OK antes del siguiente.
ADEMÁS
- Segundo taller, en Calanda o Alcorisa.
- Carreteras a 1:1 para unirlos: primero la N-211 hasta Gargallo y la N-232
hasta Monroyo; luego A-226, A-225, A-1408 y A-1409.
- N-420 hacia Gandesa si queda tiempo.
EXTRA, solo si lo pido: los pueblos restantes del plan, de uno en uno y con
las
mismas reglas. Mejor un pueblo menos que uno a medias.
HECHO CUANDO: los pueblos acordados están conectados, probados y aprobados.

## ETAPA 8: MAPA DEL JUEGO, TRÁFICO Y PULIDO (v0.8 y v0.9)
A partir de aquí no se añaden zonas nuevas.
v0.8 MAPA Y TRÁFICO
- Mapa del juego: carreteras, nombres, zonas urbanas, río e iconos bien
 dibujados, y carreteras que se descubran al pasar.
- GPS: prueba al menos 10 rutas, incluidas las que entran y salen del mod.
- Tráfico en TODAS las vías abiertas, también secundarias y calles del pueblo.
 Tiene que haberlo desde la v0.1 y aquí se ajusta:
 a) Cantidad según la vía: más en N-232 y N-211, medio en travesías y
 polígonos, poco en secundarias y calles estrechas. Usa aforos oficiales de
 tráfico si los hay; si no, dilo y lo estimamos.
 b) Tipo: camiones en las nacionales, turismos y furgonetas en el pueblo,
 vehículos agrícolas en secundarias si el juego los tiene.
 c) Hora: más en horas punta y poco de noche, si el motor lo permite.
 d) Comportamiento: respeta sentidos, límites, cedas, stops, semáforos,
 rotondas y pasos de peatones.
 e) Coches aparcados donde se aparca de verdad, sin tapar el paso.
 f) Prueba: 15 minutos parado en 10 cruces y rotondas. Sin atascos, choques,
 coches que aparecen a la vista ni que den la vuelta sin motivo.
 g) Mide los FPS con tráfico normal y alto.
- Nombres con tildes y eñes correctos.
- VIDA Y JUEGO, lo que permitan el motor y mis DLC:
 a) Peatones en aceras, plazas, paradas y pasos.
 b) Obras, controles o averías ocasionales, sin cortar la única ruta posible.
 c) Cargas creíbles entre las empresas de la zona y con el resto de Europa.
 d) Precios de combustible, multas y pagos coherentes a 1:1.
 e) Miradores e imagen propia de Alcañiz donde el juego muestre la ciudad.
- REPASO DE MOD COMPLETO. Marca cada punto como hecho, parcial, imposible por el
 motor o pendiente, con su prueba:
 señales, velocidad de cada vía, prioridades, semáforos, marcas viales, GPS,
 tráfico, coches aparcados, peatones, radares, talleres, gasolineras,
 descansos, garaje, empresas y cargas, calles y secundarias abiertas, paso en
 coche, iluminación nocturna, lluvia, sonido, vegetación, ríos, monumentos,
 miradores e iconos del mapa.
 Propón lo que yo haya olvidado, sin añadirlo hasta que te dé el OK.
v0.9 CALIDAD Y RENDIMIENTO
- Recorrido completo de día, de noche y con lluvia. Lista de fallos por
 gravedad y corrección en ese orden.
- FPS en 10 puntos frente a una ciudad del DLC Iberia, con los mismos ajustes.
 Aplica los límites de docs/estandar-calidad.md y optimiza lo que los supere.
- Revisa LOD, colisiones, objetos flotantes, texturas y luces.
- Prueba con partida nueva y con una copia de una existente.
- Prueba a actualizar el mod sobre una versión anterior y a quitarlo con el
 camión dentro y fuera de la zona. Documenta cómo hacerlo sin perder la partida.
- COMPATIBILIDAD. Prueba con un perfil limpio cada combinación que yo tenga:
 a) base + Iberia b) todos los DLC de mapa c) DLC + ProMods
 d) DLC + ProMods + mod de coche
 En cada una: carga, enlace en los dos sentidos, GPS, una entrega, servicios,
 tráfico y log sin errores nuevos. Indica el orden de carga exacto.
 Haz el parche de ProMods si hace falta. Tabla en docs/compatibilidad.md con
 versiones y resultado. Lo que no pueda probar sale como "sin probar", nunca
 como compatible.
- Otros mapas de España (Iberia ProMods Rework, More Cities Spain): se prueban si
 me lo pides, y si no, se documentan como "sin probar".
HECHO CUANDO: 2 horas de juego sin cierres, sin errores nuevos en el log y sin
fallos graves en la lista.

## ETAPA 9: ENTREGA (v1.0)
MOD
1. .scs final con icono, descripción, versión y compatible_versions correctos.
2. Prueba de instalación limpia siguiendo solo las instrucciones del README.
3. Revisa que no haya archivos extraídos del juego, imágenes de Google, marcas
 reales ni texturas sin licencia. Completa CREDITOS.
4. Release v1.0 en el repo privado, con instrucciones, capturas y limitaciones.
 No lo hagas público ni lo subas a ninguna web sin que te lo pida.
TFG
5. Tabla de resultados: objetivos del plan frente a lo conseguido, con cifras.
6. Gráficas de error de posición, perfiles de altitud y FPS, generadas por
 script y reproducibles.
7. Diagrama del proceso: datos abiertos, generador, editor y mod.
8. Comparativas foto y captura ordenadas por zona.
9. Propuesta de índice para la memoria, con qué evidencia del repo va en cada
 apartado. El texto lo escribo yo.
10. Repasa docs/uso-ia.md conmigo para que sea completo y cierto.
11. Hazme de tribunal: 20 preguntas difíciles, de una en una, y corrige mis
 respuestas sin suavizarlas.
HECHO CUANDO: otra persona instala el mod sin ayuda y yo sé explicar cada parte
del proyecto.

## ETAPA 10: AUDITORÍA DE LA v1 (v1.1)
La v1.0 está entregada y etiquetada. Trabaja en la rama v2. La v1 no se toca
salvo para arreglar fallos graves.
TAREAS
1. Divide el mod en zonas y puntúalas con docs/estandar-calidad.md.
2. Elige conmigo 30 puntos de control: 12 en Alcañiz, 10 en la Ruta del
 Silencio y 8 en carreteras y pueblos. Cada uno con coordenadas, dirección,
 hora del juego, tiempo y campo de visión.
3. Dame la guía para hacer las 30 fotos reales con el mismo encuadre, hora y luz.
4. Prueba ciega inicial: monta las parejas foto y captura al mismo tamaño, sin
 interfaz del juego y en orden aleatorio. Las verán al menos 10 personas que
 no conozcan el proyecto. Apunta aciertos y qué les hizo sospechar.
5. Clasifica cada fallo en:
 - NUESTRO: se arregla con más trabajo
 - MOTOR: ETS2 no lo permite. Demuéstralo con documentación o una prueba
 - DATOS: falta foto o medida
6. Ordena los fallos NUESTROS por mejora visual, horas y coste en FPS.
7. Arregla los fallos funcionales que arrastre la v1.
HECHO CUANDO: tengo la lista ordenada, la nota de cada zona y el resultado de la
prueba ciega como punto de partida.

## ETAPA 11: MATERIALES Y MODELOS (v1.2)
Empieza por los hitos y la primera línea de carretera de los 30 puntos.
FOTOGRAMETRÍA Y LiDAR
1. Dime qué hitos merecen fotogrametría y dame una guía de captura: número de
 fotos, recorrido, solape, luz y ajustes. Avísame de permisos y normas si hace
 falta dron o entrar en un recinto.
2. Usa la nube de puntos solo como referencia. Rehaz una malla limpia y ligera
 para el juego y pasa el detalle fino a las texturas.
3. Mide la desviación entre el modelo y la referencia. Objetivo: menos del 2 % en
 las medidas principales de cada hito.
MATERIALES
4. Biblioteca propia de la zona: piedra de sillería, mampostería, revoco viejo,
 ladrillo, teja árabe, hormigón, chapa oxidada, asfalto y tierra. A partir de
 fotos mías con luz difusa, sin sombras.
5. Calibra el color con una carta de referencia o un gris neutro en la foto.
6. Relieve y brillo creíbles: seco, mojado y pulido por el uso.
7. Rompe la repetición con variaciones, suciedad y desgaste localizado.
DETALLE DE CERCA
8. Esquinas imperfectas, marcos con profundidad, tejas irregulares, cables,
 bajantes, buzones, carteles inventados y remiendos.
9. Señales y biondas con polvo, golpes y decoloración, sin exagerar.
HECHO CUANDO: cada hito supera el 2 %, tiene comparativa aprobada en 3 distancias
(lejos, media y cerca) y respeta el presupuesto de rendimiento.

## ETAPA 12: TERRENO Y VEGETACIÓN (v1.3)
TERRENO
1. Afina el relieve junto a la carretera: cunetas, desmontes, ribazos, terrazas
 y barrancos.
2. Roca de los Órganos de Montoro y de los cortados: estratos, grietas, color y
 base con piedra suelta. Sin texturas estiradas.
3. Transiciones naturales entre asfalto, gravilla, hierba seca, tierra y roca.
4. Ríos: color, orilla, vegetación y nivel creíbles según la zona.
5. Horizonte: montañas correctas en silueta y tono desde cada punto de control.
VEGETACIÓN
6. Lista de especies por zona, con fuente. Usa las del juego que encajen y crea
 solo las que falten y se noten: olivo viejo, almendro, pino y matorral.
7. Distribución según orientación, pendiente, agua y cultivo, no al azar.
8. Ejemplares de varias edades, ramas secas, hierba en cunetas y hojarasca.
9. Prueba el paso de un nivel de detalle a otro en marcha. No debe verse saltar.
HECHO CUANDO: un recorrido grabado de 10 minutos en Alcañiz y otro en la Ruta del
Silencio no muestran huecos, repeticiones, objetos flotantes ni saltos visibles.

## ETAPA 13: LUZ, SONIDO Y VIDA (v1.4)
LUZ Y ATMÓSFERA
1. Comprueba qué puede cambiar un mod de mapa en clima, cielo, niebla y luz sin
 afectar al resto de Europa. Si solo se puede de forma global, hazlo como mod
 aparte y opcional.
2. Ajusta los puntos de control en 4 momentos: amanecer, mediodía, atardecer y
 noche. Añade lluvia y suelo mojado.
3. Luces nocturnas con color, alcance e intensidad según fotos nocturnas mías.
4. No tapes defectos con niebla, desenfoque ni exceso de contraste.
SONIDO
5. Grabaciones propias o con licencia libre: campanas, río, viento, pájaros,
 chicharras, polígono y calle.
6. Volumen y alcance naturales, distintos de día y de noche.
VIDA
7. Tráfico según vía y hora: agrícola, turistas y motos en la Ruta del Silencio,
 camiones en la N-232. Solo con vehículos que existan en el juego.
8. Gente, coches aparcados y actividad en talleres, gasolineras y polígonos.
9. Pequeñas historias: ropa tendida, obra a medias, un tractor en el arcén. Una
 o dos por zona, sin repetir.
PRIVACIDAD: sin matrículas, caras ni nombres reales en texturas o fotos.
HECHO CUANDO: los 30 puntos están aprobados de día y de noche.

## ETAPA 14: OPTIMIZACIÓN A FONDO (v1.5)
No se añade contenido. No se baja la calidad visible sin mi permiso.
MEDIR
1. Recorridos de prueba fijos y repetibles: Alcañiz, N-232, Ruta del Silencio y
 polígono. Mismo camión, hora, clima y ajustes, 3 pasadas cada uno.
2. Apunta FPS medios, 1 % más bajo, tirones, uso de CPU y GPU, memoria de vídeo,
 RAM y tiempo de carga. Compara con el DLC Iberia.
3. Encuentra las 10 escenas más pesadas y averigua si limita la CPU o la GPU.
ARREGLAR, UNO A UNO
4. Geometría: caras ocultas, objetos que no se ven y niveles de detalle mal
 ajustados.
5. Materiales y texturas: duplicados, tamaños excesivos, compresión incorrecta y
 transparencias innecesarias.
6. Vegetación: densidad según distancia, que suele ser de lo más caro.
7. Luces, sombras, tráfico y objetos con colisión que no la necesitan.
8. Reparto entre sectores para evitar tirones al cargar.
9. Tamaño final del .scs y archivos que nadie usa.
Después de cada cambio, vuelve a medir y compara capturas. Si no mejora o se
nota, se deshace.
LÍMITES
- FPS medios: como mucho un 5 % por debajo de la referencia.
- 1 % más bajo: como mucho un 10 %.
- Sin tirones apreciables en los 4 recorridos.
- Prueba en un segundo PC más modesto. Si no llega, prepara una versión ligera.
HECHO CUANDO: se cumplen los límites y no distingo las capturas de antes y
después.

## ETAPA 15: PRUEBA CIEGA Y ENTREGA (v2.0)
PRUEBA CIEGA
1. Repite la prueba de la Etapa 10 con los mismos 30 puntos y al menos 20
 personas que no la hicieran antes. Incluye a vecinos de la zona como grupo
 aparte.
2. Mismo tamaño, recorte y compresión en foto y captura. Sin interfaz ni camión.
3. Acertar al azar es el 50 %. Objetivo: menos del 65 % de aciertos en total.
 Informa también por zona, con número de respuestas y margen de error.
4. Pregunta qué delata a cada captura.
5. Corrige los 10 puntos peores y repite una vez con gente nueva.
No elijas solo las capturas buenas ni cambies el objetivo después de ver los
resultados. Si no se llega, se dice y se explica.
REVISIÓN FINAL
6. Todas las zonas con media de 4,8 y nada por debajo de 4.
7. Comprueba otra vez servicios, empresas, GPS, tráfico, compatibilidad y
 rendimiento.
8. 5 horas de juego repartidas en varias sesiones, sin cierres ni errores nuevos.
ENTREGA
9. Release v2.0 con CHANGELOG, créditos, instrucciones y versión ligera si existe.
10. Informe v1 frente a v2: notas, prueba ciega, FPS y horas.
11. Lista de lo que sigue sin ser realista por límite del motor.
HECHO CUANDO: se cumple lo anterior o queda explicado con datos por qué no.
