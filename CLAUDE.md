# Bajo Aragón para ETS2 (TFG de Rubén)

Habla siempre en español. Plan completo: [docs/plan.md](docs/plan.md). Léelo antes de empezar una etapa.

## Etapa actual
**Etapa 0 (viabilidad): terminada, pendiente del OK de Rubén.** Zaragoza-Alcañiz conducido de seguido en el juego (prueba E). Resultados y lo que queda abierto en [docs/viabilidad.md](docs/viabilidad.md). No pasar a la etapa 1 sin su OK. Antes hay que adaptar a la escala nueva lo que `docs/plan.md` da por hecho a 1:1.

Objetivo: **proyecto completo**, sin recortes por plazo. Entrega en 2027, mes por concretar. Cambios sobre el plan: [docs/decisiones.md](docs/decisiones.md).

Estándar de calidad, obligatorio desde la etapa 4: [docs/estandar-calidad.md](docs/estandar-calidad.md).

## Reglas
1. No inventar formatos, tokens, prefabs, versiones, medidas ni APIs. Verificar en los archivos del juego o en documentación; si no se puede, decirlo.
2. Distinguir tres estados: "compila", "carga sin errores en game.log.txt" y "Rubén lo ha probado en el juego". No afirmar que algo se ve bien sin una captura suya.
3. No modificar la instalación de ETS2 ni las partidas. Trabajar con copias; backup antes de escribir en `Documentos\Euro Truck Simulator 2`.
4. No subir a git archivos extraídos del juego ni de otros mods.
5. Sin logos ni marcas reales. Empresas con nombre ficticio.
6. Solo la etapa mandada. Al terminar: parar, informe de cierre y esperar el OK.
7. Si algo no es viable, decirlo pronto con 2 o 3 alternativas.
8. Preguntar antes de instalar programas, publicar o borrar archivos.

Además:
- Territorio **único y continuo**, como en la realidad: nada de zonas sueltas. Carreteras y distancias reales en [docs/ambito.md](docs/ambito.md).
- Rubén puede ir a la zona a hacer fotos y medir.
- **A la escala del juego (1:19,9), en su hueco real y unido por carretera, sin ferris ni pasos** (decisión 007, sustituye al 1:1 del plan). Conversión: `datos/escala_juego.json`. Entran todas sus carreteras reales ([docs/enlaces.md](docs/enlaces.md)).
- Radares fijos en su sitio real, con su sentido y su límite ([docs/radares.md](docs/radares.md)).
- Misma escala en toda la zona. Edificios y anchos de carretera a tamaño real, como hace SCS.
- Requisito único: juego base + DLC Iberia. Compatible con ProMods, sin incluir archivos suyos.
- Google Maps y Street View solo para mirar: no calcar, descargar ni automatizar.
- Lo que se mueva, simplifique o quite se anota en `docs/decisiones.md` con el motivo.
- Explicar el código importante a Rubén. No redactar la memoria por él.

## Entorno (comprobado el 2026-12-28)
- ETS2 1.52.0.6. ProMods 2.72 en la carpeta mod.
- PC: Xeon E5-2697A v4 (16 núcleos, 2,6 GHz), 16 GB RAM, RTX 3050 6 GB, 1080p, Windows 10.
- Coche: `BMW_3_Series_E46_1.52.scs`.
- Referencia: `referencias/bajo_aragon.jpg` (con guion bajo; el plan dice `bajo-aragon.jpg`).
- Herramientas: `source herramientas/net.sh`, luego `compilar` y `mapa <comando>`. Coordenadas: solo en `herramientas/geo.py`.
- Mapa formato 901: TruckLib 0.1.7, no actualizar. No reescribir sectores de SCS con TruckLib (cambia elementos de borde).
- Extraídos del juego: `C:/Users/Ruben/ets2-mcp/data/`. Copia de partidas: `C:/Users/Ruben/ets2-mcp/backup-2026-12-28`.
