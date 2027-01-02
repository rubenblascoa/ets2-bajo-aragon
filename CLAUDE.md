# Bajo Aragón para ETS2 (proyecto personal de Rubén)

Habla siempre en español. Plan completo: [docs/plan.md](docs/plan.md). Léelo antes de empezar una etapa.

## Etapa actual
**Etapa 6 (v0.6, Ruta del Silencio): en curso**, v0.5.1 (texto en [docs/encargos.md](docs/encargos.md)). Hechos: trazado, cuatro travesías, Órganos de Montoro, carteles y colores del mapa (041 y 042). Falta: conducirla con remolque, miradores y apartaderos, paredes de roca junto a la calzada, más pinar, Majalinos, sonido y cámaras, probar la entrega en Cantavieja e informe. La 5 se cerró el 2027-01-02 en la v0.3.6: informe y pendientes en [docs/etapa-5.md](docs/etapa-5.md), fallos en [docs/errores-prueba.md](docs/errores-prueba.md). Rubén dijo de la v0.3.2 «esta perfe la cuidad»; lo posterior, MotorLand y La Estanca incluidos, está sin probar por Rubén. La 5B no se hace (decisión 034). Hechas y pendientes de que Rubén las pruebe: la 3 (v0.1, [docs/etapa-3.md](docs/etapa-3.md)) y la 4 (v0.2, [docs/etapa-4.md](docs/etapa-4.md)). Aspecto y densidades: [docs/guia-de-estilo.md](docs/guia-de-estilo.md). Rubén mandó el 2026-12-29 seguir de una etapa a otra sin pedir permiso (decisión 015): decidir, apuntarlo y seguir; lo que solo puede hacer Rubén queda como pendiente, nunca como aprobado. Encargos de las etapas 3 a 15 y la 5B: [docs/encargos.md](docs/encargos.md). De la 2B falta que Rubén compruebe 30 elementos ([docs/etapa-2b.md](docs/etapa-2b.md)); de la 2, las hojas LiDAR y las fotos.

Objetivo: **proyecto completo**, sin recortes por plazo. Sin fecha límite. Cambios sobre el plan: [docs/decisiones.md](docs/decisiones.md). Alcance vigente, adaptado a la escala del juego: [docs/plan-escala-juego.md](docs/plan-escala-juego.md).

Estándar de calidad, obligatorio desde la etapa 4: [docs/estandar-calidad.md](docs/estandar-calidad.md).

## Reglas
1. No inventar formatos, tokens, prefabs, versiones, medidas ni APIs. Verificar en los archivos del juego o en documentación; si no se puede, decirlo.
2. Distinguir tres estados: "compila", "carga sin errores en game.log.txt" y "Rubén lo ha probado en el juego". No afirmar que algo se ve bien sin una captura suya.
3. No modificar la instalación de ETS2 ni las partidas. Trabajar con copias; backup antes de escribir en `Documentos\Euro Truck Simulator 2`.
4. No subir a git archivos extraídos del juego ni de otros mods.
5. Comercios y gasolineras de Alcañiz **con su nombre real** (Rubén, 2026-12-30, decisión 032), en letra normal: sin copiar ni descargar logos. Las empresas de carga siguen con nombre ficticio.
6. Al terminar cada etapa: informe de cierre y seguir con la siguiente (decisión 015).
7. Si algo no es viable, decirlo pronto con 2 o 3 alternativas.
8. El repositorio es público desde el 2027-01-01 (decisión 035); el mod montado (`.scs`) no se publica. No instalar programas ni borrar archivos ajenos sin decirlo.

Además:
- Territorio **único y continuo**, como en la realidad: nada de zonas sueltas. Carreteras y distancias reales en [docs/ambito.md](docs/ambito.md).
- Rubén puede ir a la zona a hacer fotos y medir.
- **Alcañiz ciudad a tamaño real, 1:1 (decisión 027).** El resto, **a la escala del juego (1:19,9), en su hueco real y unido por carretera, sin ferris ni pasos** (decisión 007, sustituye al 1:1 del plan). Conversión: `data/escala_juego.json`. Entran todas sus carreteras reales ([docs/enlaces.md](docs/enlaces.md)).
- **Obligatorio:** todas las calles de Alcañiz, también las secundarias (012); todos los pueblos que cruza la carretera, como son en la realidad (013); La Estanca, MotorLand Aragón (con su nombre real, decisión 037) y los alrededores de Alcañiz (011).
- Radares fijos en su sitio real, con su sentido y su límite ([docs/radares.md](docs/radares.md)).
- Misma escala en toda la zona. Edificios y anchos de carretera a tamaño real, como hace SCS.
- Requisito único: juego base + DLC Iberia. Compatible con ProMods, sin incluir archivos suyos.
- Google Maps y Street View solo para mirar: no calcar, descargar ni automatizar.
- Lo que se mueva, simplifique o quite se anota en `docs/decisiones.md` con el motivo.
- Explicar el código importante a Rubén.

## Entorno (comprobado el 2026-12-28)
- ETS2 1.52.0.6. ProMods 2.72 en la carpeta mod.
- PC: Xeon E5-2697A v4 (16 núcleos, 2,6 GHz), 16 GB RAM, RTX 3050 6 GB, 1080p, Windows 10.
- Coche: `BMW_3_Series_E46_1.52.scs`.
- Referencia: `referencias/bajo_aragon.jpg` (con guion bajo; el plan dice `bajo-aragon.jpg`).
- .NET 10 portátil en `C:/Users/Ruben/ets2-mcp/dotnet` (no está instalado en Windows). Rutas en `scripts/entorno.ps1`.
- Mapa formato 901: TruckLib 0.1.7, no actualizar. No reescribir sectores de SCS con TruckLib (cambia elementos de borde).
- Extraídos del juego: `C:/Users/Ruben/ets2-mcp/data/`. Copia de partidas: `C:/Users/Ruben/ets2-mcp/backup-2026-12-28`.

## Comandos
- `.\ba11`: compila, prueba, genera, valida, empaqueta e instala en `Documentos\...\mod\bajo_aragon.scs`. `-SinInstalar` lo deja en `salida/`. Monta también la ciudad (sale de `salida/replica`).
- `scripts/registro.ps1`: errores del juego con y sin el mod. **Abre el juego dos veces: avisar y esperar el OK de Rubén.**
- `scripts/ver_juego.ps1 -Mapa europe` y `scripts/grabar.ps1`: jugar en la carpeta aislada y hacer capturas. También con aviso previo. El punto de salida se pone con `scripts/datos/salida_europa.py`.
- Consultas del mapa: `source scripts/net.sh`, `compilar`, `ba11 <comando>` (lista en `src/generador/Program.cs`).
- Inventario: `python scripts/inventario/inventario.py` (20 s) y `comparar.py v1.0`. Lo que compruebe Rubén va en `data/inventario_campo.csv`, nunca a mano en `inventario.csv`.
- Réplica de Alcañiz a 1:1 (decisión 027), simulación fuera del juego: `python scripts/datos/descargar_replica.py`, `catastro_alcaniz.py`, `bash scripts/replica/todo.sh` y `python scripts/replica/laminas.py`.
- Pruebas: `dotnet test tests` y `python -m unittest discover -s tests`. No necesitan el juego y también corren en GitHub Actions.

## Repositorio
- GitHub: `rubenblascoa/ets2-bajo-aragon`, **público**: lo que se sube lo ve cualquiera. `gh` está en `C:/Program Files/GitHub CLI`.
- Una rama y un issue por etapa (`etapa-1-repositorio`). Commits pequeños en español.
- La versión está solo en `mod/manifest.sii`. Cada versión se apunta en `CHANGELOG.md` y cada dato, textura o modelo en `CREDITOS.md` antes de usarlo.
- Datos grandes: [docs/datos-grandes.md](docs/datos-grandes.md).

## Aprendido
- SCS cierra carreteras con `scheme30` ("direction blocker") y `scheme29` ("invisible wall"), y rellena los huecos con montañas `1143`. Al comprobar si un camino está libre hay que contar el tamaño de los objetos, no solo su centro.
- Una ciudad necesita 8 `map_x_offsets` y 8 `map_y_offsets`; sin ellos el juego se cierra. El editor no lo detecta: probar siempre en el juego.
- Todo nodo lleva país (España = 42).
- Nunca distribuir `europe.mbd`.
- **Límite entre sectores (cada 4 km):** el fichero de cada sector lleva todos los nodos de sus elementos, repetidos si hace falta, y el `.desc` se ensancha hasta donde lleguen. Si no, el juego se cierra. Lo hace `Insercion.cs`.
- TruckLib crea terrenos y carreteras con `Boundary = true`: un muro invisible en el borde. En terrenos sueltos, siempre `false`. Se vigila en `Muros.cs`.
- Las fotos desde arriba no bastan: conducir con `scripts/rodar.sh` (juego aislado abierto con `scripts/probar_red.sh`).
- **Nunca abrir el juego sin `-preview`:** carga la partida real de Rubén desde la nube de Steam, aunque lleve `-homedir`.
- El error `bre_tra1` del registro es del propio juego. Windows no deja llamar `con` a un archivo.
- Antes de crear una consulta nueva, mirar si ya existe en `src/generador/Consultas`.
- TruckLib no calcula la caja de visibilidad: sin `Comun.Caja` el elemento existe pero el juego no lo dibuja. Lo vigila el validador.
- **`Density` de la vegetación va al revés:** es la superficie por planta, más alto = menos plantas. Valores de SCS: `ba11 plantas`. Al tocarla, medir FPS.
- El juego admite 3 alturas de agua a la vez. Rótulos del mapa (`MapOverlay`): cuadrado fijo; los bits 17 a 24 los esconden en los zooms 0 a 7.
- En Git Bash, las rutas del juego (`/model/...`) necesitan `export MSYS_NO_PATHCONV=1`.
- Fotos en el juego aislado abierto: `scripts/mirar.sh lista nombre` (comprueba que cada orden entra; con `teclas.ps1` a secas la consola pierde órdenes).
- Lo pesado, con `python scripts/suave.py ...`: va de uno en uno y no llena la RAM. Si Rubén está jugando, `BA11_SUAVE=1` (RAM total por debajo del 85 %, pedido el 2026-12-30).
- Medir FPS: `scripts/fps.sh` con el juego aislado abierto. Ver sus límites en `docs/metricas.md`.
- **Modelos propios con varias capas de textura:** TruckLib deja en 36 los bytes por vértice de cada pieza nueva y el juego los lee mal (paredes estiradas por toda la pantalla). Lo corrige `Pasos` en `Modelos.cs`. Un `.pmc` solo choca si va en una señal.
- La ciudad se rehace entera con `bash scripts/replica/cadena.sh` (unos 5 min) y se fotografía con `scripts/replica/puntos.py` y `scripts/mirar.sh`. Su borde (`limite` en `data/ciudad_1a1.json`) no puede pasar de 2.370 m al oeste: ahí acaban los datos de altura.
- MotorLand y La Estanca se rehacen con `bash scripts/circuito/cadena.sh` (unos 3 min; si faltan los datos grandes, antes `python scripts/circuito/descargar.py`). `.\ba11` solo la lanza si no existe `salida/circuito/modelos.bin`: tras tocar `scripts/circuito`, lanzarla a mano. En `puntos.py`, el prefijo `m:` usa metros reales de esa zona.
- Si una loseta de terreno deja de verse antes que la de detrás, se ve el cielo por el hueco (pasó sobre La Estanca). El juego no admite más de 2.120 m en `ViewDistance`. El color del agua es un parámetro del material (`water_near_color`).
- Ruta del Silencio: `python scripts/silencio/montar.py` (40 s) rehace pueblos y Órganos; fotos con `scripts/silencio/vistas.py` y `scripts/mirar.sh`. Un modelo grande hay que mirarlo desde los dos sentidos: las láminas abiertas se ven huecas de lado.
- **Mapa del juego:** `MapArea` rellena por dentro lo que no sea convexo; los colores nuevos van al final de `def/map_data.sii`. Colores y nombres de las zonas: `scripts/red/zonas.py`.
- Los identificadores salen de `Identificador.cs`: si se cambia la fórmula, cambian todos y se pierde la continuidad entre versiones.
