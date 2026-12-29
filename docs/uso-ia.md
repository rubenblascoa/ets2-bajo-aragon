# Uso de IA

## 2026-12-28: preparación y etapa 0
- **Rubén:** definió objetivo, alcance, reglas y estándar de calidad; decidió hacer el proyecto completo, continuo y a 1:1; aportó el mapa de referencia. Condujo las pruebas B y C en el juego (ida, vuelta y ferry).
- **Claude Code (Opus 5.6):** guardó los documentos; descargó y analizó OSM y el MDT del IGN; escribió las herramientas de `src/` y `scripts/`; hizo las pruebas A, B y C, las cargó en el editor en una carpeta aislada y redactó `ambito.md` y `viabilidad.md`.
- **Errores de la IA corregidos en la sesión:** rutas mal calculadas por no contar las rotondas; puerto orientado al revés, detectado al medir la longitud; primera ubicación de la zona fuera del mapa mundial.
- **Otros errores de la IA, detectados al probar en el juego:** faltaban datos de la ciudad (el juego se cerraba) y el país de los nodos; dos hipótesis falsas sobre el reloj (`CityArea` y `village_area`).
- **Rubén (segunda parte):** rechazó entrar por el océano, quitó el ferry, decidió pasar a la escala del juego con carreteras continuas (decisión 007) y pidió los radares en su sitio real. Condujo las pruebas D y E.
- **Claude Code (segunda parte):** encontró la autovía cortada y los dos muros que la cerraban; hizo la inserción en sectores de SCS sin reescribirlos y las pruebas D y E.
- **Errores de la IA (segunda parte):** no detectó que una montaña de fondo cruzaba la carretera, porque solo miraba el centro de los objetos; lo mostraron las capturas de Rubén.

## 2026-12-28: etapa 1
- **Rubén:** aprobó la etapa 0 y definió la estructura y los requisitos del repositorio.
- **Claude Code (Opus 5.6):** ordenó las carpetas; escribió el comando único, el validador, el comparador de registros, las pruebas y los documentos del repositorio.
- **Errores de la IA corregidos en la sesión:** la lectura de la tabla de nodos fallaba en sectores casi vacíos; lo detectó una prueba automática.
- **Rubén (cierre):** creó un perfil nuevo, activó el mod 0.0.2 y lo cargó en su juego; pidió quitar "(prueba)" del nombre de Alcañiz; aprobó el alcance y los datos grandes.

## 2026-12-29: etapa 2
- **Rubén:** mandó la etapa y puso tres requisitos: La Estanca, MotorLand y los alrededores; todas las calles de Alcañiz; y todos los pueblos de paso como son.
- **Claude Code (Opus 5.6):** descargó OSM, IGN y Catastro; midió errores, kilómetros y curvas; buscó los enlaces en el mapa del juego; escribió fichas, lista de fotos, recortes y planos. Las horas y el radio de curva son supuestos suyos.

## 2026-12-29: etapa 2B, primera parte
- **Rubén:** definió qué se registra, las prioridades, los mínimos de cobertura y la comprobación de 30 elementos.
- **Claude Code (Opus 5.6):** generó el inventario desde OSM, IGN, DGT y Catastro; escribió el control, sus pruebas, el catálogo de señales y la guía de vídeo. Un subagente leyó las condiciones de Mapillary y el BOE.
- **Errores de la IA corregidos en la sesión:** contaba rotondas dos veces y apuntaba pasos inferiores como túneles.

## 2026-12-29: etapa 2B, segunda parte
- **Rubén:** decidió sacar las señales de YouTube y dio permiso para seguir con las etapas sin esperar.
- **Claude Code (Opus 5.6):** buscó los vídeos, leyó las señales mirándolos en el navegador, calculó su sitio y las cruzó entre autores.
- **Error de la IA corregido en la sesión:** el eje de la N-211 iba por el pueblo y no por la variante; lo delató la velocidad imposible del vídeo.

## 2026-12-29: etapa 3
- **Rubén:** definió la etapa, los límites por tramo y los radares, y mandó seguir sin esperar.
- **Claude Code (Opus 5.6):** escribió el cálculo de la red, el relieve, las velocidades, el validador y los scripts que conducen el camión en el juego aislado; decidió qué carreteras entran.
- **Errores de la IA corregidos en la sesión:** dos cierres del juego en el límite entre sectores, muros invisibles que paraban el camión y señales que faltaban en la N-232. Además abrió el juego en modo normal y cargó el perfil real de Rubén; lo cerró sin guardar y comprobó que la partida no había cambiado.
