# Bajo Aragón para Euro Truck Simulator 2

Mod de mapa que añade el Bajo Aragón (Teruel) a ETS2, en su sitio real y a la escala del juego (1:19,9). Trabajo de Fin de Grado de Rubén Blasco. **En desarrollo.**

- **Ahora mismo:** carretera continua de Zaragoza a Alcañiz por la N-232, sin relieve ni pueblos.
- **Requisitos para jugar:** ETS2 1.52 y DLC Iberia. Todavía no es compatible con ProMods.

## Construir e instalar
Hace falta Windows, ETS2 1.52 con el DLC Iberia y el SDK de .NET 10.

```
.\ba11                 compila, prueba, genera, valida, empaqueta e instala
.\ba11 -SinInstalar    lo mismo, pero lo deja en salida\bajo_aragon.scs
```

Si algo falla, no se instala nada. La versión anterior se guarda en `salida\anteriores`. Después hay que activar **Bajo Aragón** en el gestor de mods, en un perfil sin ProMods.

Para comparar los errores del juego con y sin el mod (abre el juego dos veces, unos 2 minutos):

```
powershell -ExecutionPolicy Bypass -File scripts\registro.ps1
```

Las rutas del PC están en `scripts/entorno.ps1` y se pueden cambiar con las variables `BA11_JUEGO`, `BA11_MODS` y `BA11_PRUEBA`.

## Carpetas

| Carpeta | Contenido |
|---|---|
| `src/generador` | generador y validador en C#; `Consultas` y `Etapa0` son herramientas de estudio |
| `data` | recortes de OSM y del IGN, y configuración |
| `mod` | lo escrito a mano: manifest, definiciones, icono y descripción |
| `blender` | modelos propios |
| `scripts` | construir, comparar registros, capturas y tratamiento de datos |
| `tests` | pruebas que no necesitan el juego |
| `referencias` | mapa y fotos |
| `docs` | [plan](docs/plan.md), [decisiones](docs/decisiones.md), [métricas](docs/metricas.md), [uso de IA](docs/uso-ia.md) y estudios |

## Licencia
Código: GPL v2 ([LICENSE](LICENSE)), por usar TruckLib. Los datos tienen su propia licencia: ver [CREDITOS.md](CREDITOS.md). Euro Truck Simulator 2 es de SCS Software; este proyecto no tiene relación con ellos.
