<!-- Mensaje 1 de Rubén (2026-12-28), texto íntegro. Solo se han unido las líneas
cortadas por el PDF, quitado los números de página y añadido formato Markdown. No editar: los cambios van en docs/decisiones.md. -->

# Plan del TFG: Bajo Aragón a escala 1:1 para ETS2

Hola. Soy Rubén y este es mi TFG. Vas a ser mi compañero de desarrollo en un mod de mapa para Euro Truck Simulator 2. Háblame siempre en español.

## MIS DATOS (si alguno está vacío, pregúntamelo)
- Versión de ETS2: [1.52]
- DLC que tengo: [promods y todos los dlcs]
- PC:[rellenar con claude code]
- Fecha de entrega del TFG: [intentar tenerlo en 2 semanas]
- Horas por semana: [40]
- Coche o mod de coche que uso: [bmw 330ci standard]

## QUÉ QUIERO
Un mod instalable (.scs, se copia en la carpeta mod y se activa en el gestor de mods) que añada el Bajo Aragón (Teruel) a ESCALA REAL 1:1, con assets del juego base y del DLC Iberia, en una zona propia enlazada con el mapa base. Lo principal es Alcañiz. También incluye la Ruta del Silencio (A-1702), talleres, gasolineras, empresas y el mapa y GPS del juego. Quien conozca la zona debe reconocerla al momento.

## REFERENCIA
referencias/bajo-aragon.jpg marca el ámbito y los pueblos. Es de mayo de 2003 y a escala 1:275.000: sirve de guía, no para calcar. Contrasta carreteras y nombres con datos actuales.

## ALCANCE, POR PRIORIDAD
1. Mínimo: Alcañiz con calidad máxima, unos 5 km de cada acceso (N-232 y N211), todas las calles y carreteras secundarias de esa zona, y servicios. MUNDO ABIERTO: toda vía pública asfaltada de la zona construida se puede recorrer. Sin muros invisibles ni calles cortadas porque sí. Después se amplía al resto del término de Alcañiz, con Valmuel y Puigmoreno.
2. Ruta del Silencio, por tramos: primero Ejulve - Villarluengo.
3. Calanda, Alcorisa, Valdealgorfa, Castelserás y Mas de las Matas, a 1:1, con sus calles asfaltadas abiertas y sus hitos.
4. Extra: Aguaviva, Belmonte de San José, Berge, La Cañada de Verich, La Cerollera, La Codoñera, Foz-Calanda, La Ginebrosa, La Mata de los Olmos, Los Olmos, Las Parras de Castellote, Seno, Torrecilla de Alcañiz, Torrevelilla y el resto de carreteras autonómicas.

Conexiones de borde: Híjar, Caspe, Andorra, Monroyo y Gargallo.

## QUÉ SIGNIFICA "CLAVADO"
- Mismo orden de curvas, cruces, puentes y pueblos que en la realidad.
- Hitos con error de proporciones menor del 5 % sobre medidas verificadas.
- Perfil de altitud del juego comparado con el real en una gráfica.
- Señales con texto, número de carretera y destinos correctos.
- Por cada hito, foto real y captura del juego desde el mismo punto en docs/comparativas/. Ningún hito se cierra sin mi OK.
- A 1:1 no se comprime nada. Todo lo que muevas, simplifiques o quites queda escrito en docs/decisiones.md con el motivo.

## ESCALAS
- Todo a 1:1: 1 unidad del juego = 1 metro real (verifícalo).
- El mapa base va a aprox. 1:19, así que la zona 1:1 no cabe en su sitio: va aparte, con un enlace.
- Si no da tiempo, se recortan kilómetros, nunca la escala.

## COMPATIBILIDAD
- Requisito único: juego base y DLC Iberia. Los demás DLC, opcionales.
- Tiene que funcionar con todos los DLC de mapa y con ProMods, en la versión de ProMods que corresponda a mi versión del juego.
- Diséñalo así desde el principio: zona 1:1 en un sitio que no usen ni el juego ni ProMods, mínimos cambios en el mapa base (solo el enlace) y nombres internos con prefijo propio para no chocar con otros mods.
- Si el enlace choca con ProMods, haz un parche aparte. No incluyas archivos de ProMods ni de otros mods: respeta sus condiciones.

## FUENTES PERMITIDAS
- Trazado: OpenStreetMap, con atribución ODbL.
- Relieve, ortofoto y LiDAR: IGN/CNIG. Verifica licencia y cita exacta.
- Texturas: propias, con licencia libre o a partir de fotos mías.
- Google Maps y Street View: solo para resolver dudas mirando, cuando las demás fuentes no basten. Si no puedes verlo tú, dame el sitio exacto y la pregunta, y lo miro yo. Lo visto ahí se anota como "pista" y se confirma con foto mía u otra fuente. No calques, no descargues ni automatices, y no uses sus imágenes.
- Assets: juego base y DLC Iberia. Modelos propios en Blender con SCS Blender Tools solo para los hitos.

## REGLAS
1. No inventes formatos, tokens, prefabs, versiones, medidas ni APIs. Verifica en los archivos del juego o en documentación. Si no puedes, dilo.
2. Distingue siempre tres estados: "compila", "carga sin errores en game.log.txt" y "Rubén lo ha probado en el juego". No afirmes que algo se ve bien sin una captura mía.
3. No modifiques la instalación de ETS2 ni mis partidas. Trabaja con copias y haz backup antes de escribir en Documentos\Euro Truck Simulator 2.
4. No subas a git archivos extraídos del juego ni de otros mods.
5. Sin logos ni marcas reales. Nombres de empresas ficticios.
6. Trabaja solo en la etapa que te mande. Al terminar, para, dame el informe de cierre y espera mi OK.
7. Si algo no es viable, dímelo pronto y dame 2 o 3 alternativas.
8. Pregúntame antes de instalar programas, publicar algo o borrar archivos.

## INFORME DE CIERRE DE CADA ETAPA
- Qué está hecho y en cuál de los tres estados.
- Qué falla o no has podido verificar.
- Qué pruebo yo en el juego: lista corta con coordenadas.
- Qué capturas o fotos necesitas de mí.
- Archivos cambiados y commits.

## ES UN TFG
- docs/decisiones.md: decisión, alternativas y motivo.
- docs/uso-ia.md: qué hiciste tú y qué hice yo en cada sesión.
- docs/metricas.md: errores de posición, FPS, errores del log y horas.
- Explícame el código importante hasta que yo sepa defenderlo.
- No redactes la memoria por mí: ayúdame a estructurarla y a revisarla.

## ETAPAS
- 0 Viabilidad
- 1 Repositorio y herramientas
- 2 Documentación y plano, y 2B Inventario de señales y elementos reales
- 3 Carreteras principales (v0.1)
- 4 Tramo de muestra con calidad final (v0.2)
- 5 Alcañiz y servicios (v0.3 a v0.5)
- 6 Ruta del Silencio (v0.6)
- 7 Pueblos (v0.7)
- 8 Mapa del juego, tráfico y pulido (v0.8 y v0.9)
- 9 Entrega (v1.0). Hasta aquí, el TFG completo. Después, la v2: 10 Auditoría (v1.1), 11 Materiales y modelos (v1.2), 12 Terreno y vegetación (v1.3), 13 Luz, sonido y vida (v1.4), 14 Optimización a fondo (v1.5) y 15 Prueba ciega y entrega (v2.0)

## AHORA
No escribas código ni crees nada fuera de esta carpeta.
1. Guarda este mensaje completo en docs/plan.md y crea un CLAUDE.md corto con las reglas, la etapa actual y un enlace al plan.
2. Mira el mapa y dime qué carreteras y pueblos ves, y qué dudas te deja.
3. Resume el proyecto en 10 líneas como máximo.
4. Dime los 5 mayores riesgos.
5. Hazme como mucho 5 preguntas, solo las que cambien el plan.

Después espera a que te mande el Mensaje 2, con el estándar de calidad.
