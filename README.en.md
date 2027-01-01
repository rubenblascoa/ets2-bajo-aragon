<div align="center">

<img src="docs/fotos/castillo.jpg" alt="Alcañiz castle inside Euro Truck Simulator 2" width="100%" />

<h1><picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/truck.svg?color=white"><img src="https://api.iconify.design/lucide/truck.svg?color=black" alt="" width="32" align="center"></picture> Bajo Aragón · ETS2 <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/mountain.svg?color=white"><img src="https://api.iconify.design/lucide/mountain.svg?color=black" alt="" width="32" align="center"></picture></h1>

[Español](README.md) · **English**

---

**Alcañiz at full size and the roads of Bajo Aragón, inside Euro Truck Simulator 2.**

![ETS2](https://img.shields.io/badge/ETS2-1.52-black?style=flat-square)
![DLC](https://img.shields.io/badge/DLC-Iberia-black?style=flat-square)
![Version](https://img.shields.io/badge/mod-v0.3.5-black?style=flat-square)
![Stack](https://img.shields.io/badge/Stack-C%23%20%7C%20Python-black?style=flat-square)
[![License: GPL v2](https://img.shields.io/badge/License-GPL%20v2-lightgrey.svg?style=flat-square)](LICENSE)
![In development](https://img.shields.io/badge/In%20development-orange?style=flat-square)

**Bajo Aragón** is a map mod that adds this district of Teruel (Spain) to ETS2, in its real location and connected by road to the game map. The town of Alcañiz is built at **1:1 scale**: its streets, its slopes and more than 2,600 buildings come from public data (Spanish Cadastre, IGN and OpenStreetMap), and a custom generator turns them into a map you can drive.

[See the town](#the-town) · [How it works](#how-it-works) · [Roadmap](#roadmap) · [Report a bug](https://github.com/rubenblascoa/ets2-bajo-aragon/issues)

---

</div>

<a id="the-town"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/camera.svg?color=white"><img src="https://api.iconify.design/lucide/camera.svg?color=black" alt="" width="26" align="center"></picture> The town

These are screenshots from the game with the mod loaded. Only the game panels and the mouse pointer have been removed.

<table>
<tr>
<td width="50%"><img src="docs/fotos/santa-maria.jpg" alt="Santa María la Mayor, with its Gothic tower and dome"><br><sub>Santa María la Mayor, with its Gothic tower and dome</sub></td>
<td width="50%"><img src="docs/fotos/lonja-y-ayuntamiento.jpg" alt="The Lonja and the Town Hall, in Plaza de España"><br><sub>The Lonja and the Town Hall, in Plaza de España</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/fotos/cerro-del-castillo.jpg" alt="Castle hill"><br><sub>Castle hill</sub></td>
<td width="50%"><img src="docs/fotos/valle-del-guadalope.jpg" alt="The castle slope and the river plain"><br><sub>The castle slope and the river plain</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/fotos/avenida.jpg" alt="An avenue in the newer part of town"><br><sub>An avenue in the newer part of town</sub></td>
<td width="50%"><img src="docs/fotos/calle-en-cuesta.jpg" alt="Slopes follow the real terrain"><br><sub>Slopes follow the real terrain</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/fotos/calle-en-curva.jpg" alt="Curved blocks, with their footprint from the Cadastre"><br><sub>Curved blocks, with their footprint from the Cadastre</sub></td>
<td width="50%"><img src="docs/fotos/ronda.jpg" alt="A tree-lined way out of town"><br><sub>A tree-lined way out of town</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/fotos/senales.jpg" alt="Direction signs at junctions"><br><sub>Direction signs at junctions</sub></td>
<td width="50%"><img src="docs/fotos/noche.jpg" alt="At night, with street lamps and lit shop windows"><br><sub>At night, with street lamps and lit shop windows</sub></td>
</tr>
</table>

<div align="center">
<img src="docs/fotos/desde-el-aire.jpg" alt="Alcañiz from the air" width="100%" />
<sub>From the air: every block is a custom model</sub>
</div>

---

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/bar-chart-3.svg?color=white"><img src="https://api.iconify.design/lucide/bar-chart-3.svg?color=black" alt="" width="26" align="center"></picture> In numbers

| | |
|---|---|
| **Scale of Alcañiz** | 1:1 (the rest of the map uses the game's 1:19.9) |
| **Buildings** | more than 2,600, with footprints and heights from the Cadastre |
| **Streets** | about 35 km, 158 of them named, side streets included |
| **Junctions** | 330, each one made to measure |
| **Signs** | more than 470: stop, give way, crossings, limits and directions |
| **Services** | petrol stations, workshops, a garage and companies with cargo |
| **Roads in the district** | main network of about 608 real km, at game scale |

---

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/scale.svg?color=white"><img src="https://api.iconify.design/lucide/scale.svg?color=black" alt="" width="26" align="center"></picture> The problem and the solution

| The problem | How it is solved here |
|---|---|
| ETS2 shrinks distances about 20 times, so a town becomes four streets | Alcañiz sits at 1:1 in a free area of the map and joins the scaled roads |
| The game's junctions are fixed pieces that do not fit real streets | A generator builds a custom junction wherever streets meet |
| Placing thousands of buildings by hand is not feasible | Each block is raised automatically from its Cadastre record |
| A map error closes the game without explanation | A validator checks every item before packaging; if anything fails, nothing is installed |

---

<a id="how-it-works"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/folder-tree.svg?color=white"><img src="https://api.iconify.design/lucide/folder-tree.svg?color=black" alt="" width="26" align="center"></picture> How it works

```mermaid
flowchart LR
  A[Cadastre<br>buildings and heights] --> D[Python<br>1:1 replica]
  B[IGN<br>terrain] --> D
  C[OpenStreetMap<br>streets and signs] --> D
  D --> E[C# generator<br>map, junctions and models]
  E --> F{Validator<br>and tests}
  F -->|all good| G[bajo_aragon.scs]
  F -->|something fails| H[not installed]
```

* **`scripts/replica/`** levels the streets, works out the junctions, raises the buildings and places trees, lamps, benches, parked cars and signs. Each street's speed limit comes from OpenStreetMap and matches on the sign and on the GPS. Direction signs use the shortest route to each destination; they do not copy the real panels.
* **`src/generador/`** writes the map with [TruckLib](https://github.com/sk-zk/TruckLib) and creates models, junctions and collisions. The asphalt under the wheels is the game's own, so the steering wheel responds as on any other road.
* **`tests/` and the validator** run the tests and check more than 21,000 items on every build.

The code comments and the documents in `docs` are in Spanish.

---

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/eye.svg?color=white"><img src="https://api.iconify.design/lucide/eye.svg?color=black" alt="" width="26" align="center"></picture> Real and replica

<div align="center">
<img src="docs/esquemas/18-real-y-replica.png" alt="Real aerial photo and replica of Plaza Constitución and the bullring" width="75%" />

<sub>Plaza Constitución and the bullring. Top: PNOA orthophoto (CC BY 4.0 scne.es). Bottom: the simulation used to design it.</sub>
</div>

---

<a id="roadmap"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/map.svg?color=white"><img src="https://api.iconify.design/lucide/map.svg?color=black" alt="" width="26" align="center"></picture> Roadmap

| Version | Contents | Status |
|---|---|---|
| v0.1 | Main road network | done, full test pending |
| v0.2 | Sample stretch at final quality | done, full test pending |
| **v0.3 to v0.5** | **Alcañiz at full size, services and surroundings** | **in progress** |
| v0.6 | Ruta del Silencio (A-1702) | next |
| v0.7 | Villages along the roads | pending |
| v0.8 to v1.0 | Map, traffic and polish | pending |

---

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/hard-drive.svg?color=white"><img src="https://api.iconify.design/lucide/hard-drive.svg?color=black" alt="" width="26" align="center"></picture> Requirements and installation

* **To play:** ETS2 1.52 and the Iberia DLC, on a profile without ProMods (not compatible yet).
* **To build it:** also Windows, the .NET 10 SDK and Python.

```powershell
.\ba11                 # compiles, tests, generates, validates, packages and installs
.\ba11 -SinInstalar    # same, but leaves it in salida\bajo_aragon.scs
```

The town is prepared first with `scripts/replica/cadena.sh`. [Large data files](docs/datos-grandes.md) are not in the repository. PC paths are set in `scripts/entorno.ps1`.

> **There is no ready-made download.** The `.scs` includes two modified sectors of the SCS map, so everyone generates it from their own copy of the game.

---

## <picture><source media="(prefers-color-scheme: dark)" srcset="https://api.iconify.design/lucide/scroll-text.svg?color=white"><img src="https://api.iconify.design/lucide/scroll-text.svg?color=black" alt="" width="26" align="center"></picture> Licence and credits

* **Code:** [GPL v2](LICENSE), because it uses TruckLib.
* **Data:** © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL); terrain and orthophoto, CC BY 4.0 [scne.es](https://www.scne.es); buildings, Dirección General del Catastro. Full list in [CREDITOS.md](CREDITOS.md).
* **Euro Truck Simulator 2** belongs to SCS Software. This project is not affiliated with them and includes no game files. Shop names shown belong to their owners.

<div align="center">

---

Made by **[Rubén Blasco Armengod](https://github.com/rubenblascoa)**

</div>
