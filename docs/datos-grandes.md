# Datos grandes del IGN (aprobado por Rubén el 2026-12-29)

**Problema:** el LiDAR, la ortofoto y el MDT de toda la comarca ocupan demasiado para git. GitHub avisa a partir de 50 MB por archivo y rechaza los de más de 100 MB.

**Propuesta: en git solo entra lo pequeño y la receta para volver a sacar lo grande.**
1. **Originales** en `data/grande/`, que git ignora. Son descargas del IGN: si se pierden, se vuelven a bajar.
2. **Lista** `data/ign/fuentes.csv` en git: producto, hoja, dirección, fecha, tamaño, SHA-256 y texto de atribución. Así consta de dónde sale cada dato, y se sabe si el IGN lo cambia.
3. **Recortes** listos para el generador en `data/ign/`, en git, de 5 MB como mucho cada uno. A 1:19,9 el relieve no necesita los 5 m del original: con menos detalle basta.
   El uso del suelo de la Ruta del Silencio (`data/grande/osm/suelo_silencio.json`) se baja con `scripts/datos/descargar_suelo_silencio.py`.
4. **Copia** de `data/grande/` en un disco externo, a cargo de Rubén.

**Alternativas descartadas:**
- *Git LFS:* el espacio y el tráfico gratuitos son limitados, y son datos que cualquiera puede bajar del IGN.
- *Google Drive:* funciona, pero no deja constancia de qué versión se usó.
