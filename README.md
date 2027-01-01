<div align="center">

<img src="docs/fotos/castillo.jpg" alt="Castillo de Alcañiz dentro de Euro Truck Simulator 2" width="100%" />

<h1><picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/truck.svg?color=white"><img src="https://api.iconify.design/lucide/truck.svg?color=black" alt="" width="32" align="center"></picture> Bajo Aragón · ETS2 <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/mountain.svg?color=white"><img src="https://api.iconify.design/lucide/mountain.svg?color=black" alt="" width="32" align="center"></picture></h1>

**Español** · [English](README.en.md)

---

**Alcañiz a tamaño real y las carreteras del Bajo Aragón, dentro de Euro Truck Simulator 2.**

![ETS2](https://img.shields.io/badge/ETS2-1.52-black?style=flat-square)
![DLC](https://img.shields.io/badge/DLC-Iberia-black?style=flat-square)
![Version](https://img.shields.io/badge/mod-v0.3.5-black?style=flat-square)
![Stack](https://img.shields.io/badge/Stack-C%23%20%7C%20Python-black?style=flat-square)
[![License: GPL v2](https://img.shields.io/badge/License-GPL%20v2-lightgrey.svg?style=flat-square)](LICENSE)
![En desarrollo](https://img.shields.io/badge/En%20desarrollo-orange?style=flat-square)

**Bajo Aragón** es un mod de mapa que añade esta comarca de Teruel a ETS2, en su sitio real y unida por carretera al mapa del juego. La ciudad de Alcañiz está a **escala 1:1**: sus calles, sus cuestas y más de 2.600 edificios salen de datos públicos (Catastro, IGN y OpenStreetMap) y un generador propio los convierte en un mapa que se puede conducir.

[Ver la ciudad](#la-ciudad) · [Cómo funciona](#como-funciona) · [Hoja de ruta](#hoja-de-ruta) · [Avisar de un error](https://github.com/rubenblascoa/ets2-bajo-aragon/issues)

---

</div>

<a id="la-ciudad"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/camera.svg?color=white"><img src="https://api.iconify.design/lucide/camera.svg?color=black" alt="" width="26" align="center"></picture> La ciudad

Son capturas del propio juego con el mod puesto. Solo se han recortado los paneles y el puntero del ratón.

<table>
<tr>
<td width="50%"><img src="docs/fotos/santa-maria.jpg" alt="Santa María la Mayor, con su torre gótica y la cúpula"><br><sub>Santa María la Mayor, con su torre gótica y la cúpula</sub></td>
<td width="50%"><img src="docs/fotos/lonja-y-ayuntamiento.jpg" alt="La Lonja y el Ayuntamiento, en la plaza de España"><br><sub>La Lonja y el Ayuntamiento, en la plaza de España</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/fotos/cerro-del-castillo.jpg" alt="El cerro del castillo"><br><sub>El cerro del castillo</sub></td>
<td width="50%"><img src="docs/fotos/valle-del-guadalope.jpg" alt="La ladera del castillo y la vega"><br><sub>La ladera del castillo y la vega</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/fotos/avenida.jpg" alt="Una avenida del ensanche"><br><sub>Una avenida del ensanche</sub></td>
<td width="50%"><img src="docs/fotos/calle-en-cuesta.jpg" alt="Las cuestas siguen el relieve real"><br><sub>Las cuestas siguen el relieve real</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/fotos/calle-en-curva.jpg" alt="Bloques en curva, con su planta del Catastro"><br><sub>Bloques en curva, con su planta del Catastro</sub></td>
<td width="50%"><img src="docs/fotos/ronda.jpg" alt="Salida arbolada"><br><sub>Salida arbolada</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/fotos/senales.jpg" alt="Flechas de dirección en los cruces"><br><sub>Flechas de dirección en los cruces</sub></td>
<td width="50%"><img src="docs/fotos/noche.jpg" alt="De noche, con farolas y escaparates"><br><sub>De noche, con farolas y escaparates</sub></td>
</tr>
</table>

<div align="center">
<img src="docs/fotos/desde-el-aire.jpg" alt="Alcañiz desde el aire" width="100%" />
<sub>Desde el aire: cada manzana es un modelo propio</sub>
</div>

---

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/bar-chart-3.svg?color=white"><img src="https://api.iconify.design/lucide/bar-chart-3.svg?color=black" alt="" width="26" align="center"></picture> En cifras

| | |
|---|---|
| **Escala de Alcañiz** | 1:1 (el resto del mapa, a la del juego: 1:19,9) |
| **Edificios** | más de 2.600, con la planta y las alturas del Catastro |
| **Calles** | unos 35 km, 158 con nombre, también las secundarias |
| **Cruces** | 330, hechos a medida uno por uno |
| **Señales** | más de 470: stops, cedas, pasos, límites y direcciones |
| **Servicios** | gasolineras, talleres, garaje y empresas con carga |
| **Carreteras de la comarca** | red principal de unos 608 km reales, a la escala del juego |

---

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/scale.svg?color=white"><img src="https://api.iconify.design/lucide/scale.svg?color=black" alt="" width="26" align="center"></picture> El problema y la solución

| El problema | Cómo se resuelve aquí |
|---|---|
| ETS2 reduce las distancias unas 20 veces: una ciudad se queda en cuatro calles | Alcañiz va a 1:1 en el hueco libre del mapa y se une a las carreteras a escala |
| Los cruces del juego son piezas fijas que no encajan en calles reales | Un generador crea un cruce propio para cada encuentro de calles |
| Poner miles de edificios a mano es inviable | Cada manzana se levanta sola a partir de su ficha del Catastro |
| Un error en el mapa cierra el juego sin explicar nada | Un validador revisa cada elemento antes de empaquetar; si algo falla, no se instala |

---

<a id="como-funciona"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/folder-tree.svg?color=white"><img src="https://api.iconify.design/lucide/folder-tree.svg?color=black" alt="" width="26" align="center"></picture> Cómo funciona

```mermaid
flowchart LR
  A[Catastro<br>edificios y alturas] --> D[Python<br>réplica a 1:1]
  B[IGN<br>relieve] --> D
  C[OpenStreetMap<br>calles y señales] --> D
  D --> E[Generador en C#<br>mapa, cruces y modelos]
  E --> F{Validador<br>y pruebas}
  F -->|todo bien| G[bajo_aragon.scs]
  F -->|algo falla| H[no se instala]
```

### 1. De los datos a la ciudad
* **`scripts/replica/`**
  * **Qué hace:** nivela las calles, calcula los cruces, levanta los edificios y coloca árboles, farolas, bancos, coches aparcados y señales.
  * **Detalle:** el límite de cada calle sale de OpenStreetMap y coincide en la señal y en el navegador. Las flechas se calculan con el camino más corto a cada destino; no copian los carteles reales.

### 2. Del diseño al juego
* **`src/generador/`**
  * **Qué hace:** escribe el mapa con [TruckLib](https://github.com/sk-zk/TruckLib) y crea los modelos, los cruces y las colisiones.
  * **Detalle:** el asfalto que pisan las ruedas es el del propio juego, para que el volante responda igual que en cualquier carretera.

### 3. Comprobaciones
* **`tests/` y el validador**
  * **Qué hace:** pasa las pruebas y revisa más de 21.000 elementos en cada montaje.
  * **Detalle:** se distingue siempre entre «compila», «carga sin errores» y «probado conduciendo».

| Carpeta | Contenido |
|---|---|
| `src/generador` | generador, validador y consultas del mapa (C#) |
| `scripts` | réplica de la ciudad, montaje y capturas (Python, Bash y PowerShell) |
| `data` | recortes de datos abiertos y configuración |
| `mod` | lo escrito a mano: definiciones, texturas propias e icono |
| `tests` | pruebas que no necesitan el juego |
| `docs` | [plan](docs/plan.md), [decisiones](docs/decisiones.md), [errores](docs/errores-prueba.md), [métricas](docs/metricas.md) y [uso de IA](docs/uso-ia.md) |

---

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/eye.svg?color=white"><img src="https://api.iconify.design/lucide/eye.svg?color=black" alt="" width="26" align="center"></picture> Real y réplica

<div align="center">
<img src="docs/esquemas/18-real-y-replica.png" alt="Foto aérea real y réplica de la plaza Constitución y la plaza de toros" width="75%" />

<sub>Plaza Constitución y plaza de toros. Arriba, ortofoto PNOA (CC BY 4.0 scne.es). Abajo, la simulación con la que se diseñó.</sub>
</div>

---

<a id="hoja-de-ruta"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/map.svg?color=white"><img src="https://api.iconify.design/lucide/map.svg?color=black" alt="" width="26" align="center"></picture> Hoja de ruta

<div align="center">
<img src="docs/esquemas/01-general.png" alt="Esquema general del mapa" width="85%" />
</div>

| Versión | Contenido | Estado |
|---|---|---|
| v0.1 | Red de carreteras principales | hecha, falta probarla entera |
| v0.2 | Tramo de muestra con calidad final | hecha, falta probarla entera |
| **v0.3 a v0.5** | **Alcañiz a tamaño real, servicios y alrededores** | **en curso** |
| v0.6 | Ruta del Silencio (A-1702) | siguiente |
| v0.7 | Pueblos de paso | pendiente |
| v0.8 a v1.0 | Mapa, tráfico y pulido | pendiente |

El detalle de cada versión está en el [CHANGELOG](CHANGELOG.md).

---

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/hard-drive.svg?color=white"><img src="https://api.iconify.design/lucide/hard-drive.svg?color=black" alt="" width="26" align="center"></picture> Requisitos e instalación

* **Para jugar:** ETS2 1.52 y el DLC Iberia, en un perfil sin ProMods (todavía no es compatible).
* **Para montarlo:** además, Windows, el SDK de .NET 10 y Python.

```powershell
.\ba11                 # compila, prueba, genera, valida, empaqueta e instala
.\ba11 -SinInstalar    # lo mismo, pero lo deja en salida\bajo_aragon.scs
```

La ciudad se prepara antes con `scripts/replica/cadena.sh`. Los [datos grandes](docs/datos-grandes.md) no están en el repositorio. Las rutas del PC se cambian en `scripts/entorno.ps1`.

> **No hay descarga del mod ya montado.** El `.scs` incluye dos sectores del mapa de SCS modificados, así que cada uno lo genera a partir de su propia copia del juego.

---

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/scroll-text.svg?color=white"><img src="https://api.iconify.design/lucide/scroll-text.svg?color=black" alt="" width="26" align="center"></picture> Licencia y créditos

* **Código:** [GPL v2](LICENSE), por usar TruckLib.
* **Datos:** © colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL); relieve y ortofoto, CC BY 4.0 [scne.es](https://www.scne.es); edificios, Dirección General del Catastro. Lista completa en [CREDITOS.md](CREDITOS.md).
* **Euro Truck Simulator 2** es de SCS Software. Este proyecto no tiene relación con ellos y no incluye archivos del juego. Los nombres de comercios que aparecen son de sus dueños.

<div align="center">

---

Hecho por **[Rubén Blasco Armengod](https://github.com/rubenblascoa)**

</div>
