# Etapa 0: viabilidad (2026-12-28)

**Conclusión: viable, a la escala del juego (1:19,9) y en su sitio real** (decisión 007). Rubén ha conducido de Zaragoza a Alcañiz por una carretera continua, con GPS y tráfico. Las pruebas A a D, a 1:1, quedan como antecedente: funcionaban, pero la zona no cabía en su hueco.

| Prueba | Compila | Carga sin errores nuevos | Rubén lo ha probado |
|---|---|---|---|
| A. Abrir y guardar | sí | no aplica | no aplica |
| B. Objeto en Zaragoza | sí | sí, salvo comparar `bre_tra1` sin mods | **sí** |
| C. 2 km a 1:1 | sí | sí, salvo comparar `bre_tra1` sin mods | **sí** (ida, vuelta y ferry) |
| D. Paso sin barco | sí | sí, salvo `bre_tra1` | **sí** (ida) |
| E. Zaragoza - Alcañiz a escala del juego | sí | sí, salvo `bre_tra1` | **sí** (ida) |

### Probado en el juego (28/12/2026, Europa completa, carpeta aislada, sin ProMods)
Rubén condujo la prueba C desde el puerto hasta casi el final, a 90 km/h: "va perfe". Datos sacados de capturas cada 8 s.

| Situación | Minutos de juego por minuto real |
|---|---|
| Parado (dentro o fuera de ciudad) | unos 3 |
| En marcha, km sur | unos 19 (10:08 a 10:16 en 25 s) |
| En marcha, km norte, con `CityArea` | **unos 19-20** (10:18 a 10:26 en 24 s) |

- **`CityArea` sola no cambia el reloj**: solo pone el nombre. La propuesta inicial de este documento era incorrecta.
- `IsCityRoad` tampoco sirve: es una marca antigua que ninguna de las 34.102 carreteras de Iberia usa.
- **`village_area` tampoco lo cambia** (segundo viaje: 10:17 a 10:22 en 16 s, con límite 80 y con límite 50).
- La documentación de map-docs dice que la escala 3 se aplica dentro de las áreas de ciudad, y un mod para Gotemburgo arregló su reloj agrandándolas. Nuestra área tiene los mismos campos que las reales. **Control hecho en Zaragoza:** ahí sí se frena en marcha (10:10 a 10:12 en 55 s, unos ×3) con límite 90. El mecanismo funciona en esta versión y sin bajar la velocidad; a nuestra zona le falta algo. **Causa sin encontrar.**
- Funcionan: carretera, tráfico, GPS, rótulo de Alcañiz y límites por tramo (80 y 50).
- **Ferry probado por Rubén:** Bajo Aragón - Valencia, 1 h de juego y 0 €, llega bien a Valencia. El sentido Valencia - Bajo Aragón no se ha probado.
- **Cuelgue corregido:** a la ciudad le faltaban `map_x_offsets` y `map_y_offsets`. El editor no lo detecta: hay que probar siempre también en el juego.
- **Error nuestro en el log, "Missing country info":** los nodos no llevaban país. Corregido (España = 42) y comprobado: ya no aparece.
- En el segundo viaje queda un solo error, la ruta `bre_tra1`, que no menciona nada nuestro (sus dos UID no están en ninguno de nuestros ficheros; falta compararla con el juego sin mods).
- **Prueba B vista por Rubén:** dinosaurio verde junto a la autovía de Zaragoza, también en las capturas.
- Sin probar: pagos, distancia del GPS, ProMods con la prueba C y sentido Valencia - Bajo Aragón.

## 1. Versiones
- ETS2 **1.52.0.6** (`game.log.txt`). DLC Iberia instalado y montado.
- Mapa: los 400 sectores revisados (272 base, 128 Iberia) son formato **901**, descriptor 2. La cabecera `europe.mbd` del juego es formato 900 (69 bytes). Nuestro mod no la incluye.
- TruckLib **0.1.7** (mayo de 2025): última versión para el 901 (ETS2 1.51 a 1.54). Desde la 0.2 ya no sirve. Se usa la copia local con dos correcciones traídas de versiones posteriores.
- Mods activos en la última partida: ProMods 2.72, ProMods Middle-East, The Great Steppe, ProMods Trailer & Company, gráficos (Enhanced Graphics), tráfico (Jazzycat, TrafficManiac), BMW Serie 3 E46 y varios de Workshop. Ese registro tiene 731 errores, ajenos a este proyecto.

## 2. Herramientas evaluadas
| Recurso | Licencia | Compatibilidad | Uso |
|---|---|---|---|
| TruckLib | GPL-2.0 | 0.1.7 para 901 | Base de nuestras herramientas |
| Extractor (sk-zk) | GPL-2.0 | HashFS v1 y v2 | No hace falta: TruckLib lee los `.scs` |
| map-docs | sin licencia | documenta 907 y cambios desde 900 | Solo consulta |
| osm2ets | GPL-3.0 | solo formato 907 (1.59 a 1.61) | Consulta de ideas; no se puede ejecutar aquí ni copiar código sin asumir su licencia |
| SCS_ModdingGuide | CC BY-SA 4.0 | de 2019 | Conceptos del editor |
| Wiki de SCS | - | manifest.sii sí; sin guía de la 1.52 | Referencia oficial |

Datos: OSM (ODbL) y MDT del IGN a 2 y 5 m, **CC BY 4.0 scne.es**, leído en las condiciones del propio servicio WCS.

## 3. Prueba A: abrir y guardar Iberia
128 sectores, 543.955 elementos y 728.988 nodos.
- **No se pierde nada:** mismos elementos y nodos, y ninguna posición cambia (0,0 mm).
- **Sí se altera el reparto:** TruckLib asigna cada elemento al sector de su centro. Cambian de sector algunos de borde: aparecen 4 sectores y desaparecen 2.
- **Consecuencia:** no se debe reescribir un sector de SCS con TruckLib. Para modificar uno se inserta el elemento en el fichero original y el resto queda idéntico byte a byte. En nuestra zona, con sectores solo nuestros, no hay problema.

## 4. Prueba B: objeto en Zaragoza
Estatua de brontosaurio del juego base (`0505m`), a escala 6, en x = -49962, z = 44198. Sector `sec-0013+0011`: de 6.909 a 6.910 elementos, 0 perdidos.
Sustituye un sector real, así que **no es compatible con ProMods**. Es solo una prueba técnica.

## 5. Prueba C: 2 km a 1:1
A-1409, entrada a Alcañiz desde Castelserás (vía OSM 50235794).

| Medida | Resultado | Límite |
|---|---|---|
| Longitud real / juego | 2.053,8 m / 2.054,8 m | - |
| Error de longitud | 0,05 % | 1 % |
| Desvío máximo del eje de OSM | 0,54 m | 2 m |
| Ajuste máximo de la rasante | 0,64 m | - |

El desvío es respecto a OSM; falta contrastar OSM con la ortofoto. El terreno lateral es plano y provisional.

### Dónde va la zona
- Base, DLC y ProMods (con Middle-East y Great Steppe) ocupan 1.363 sectores. Solo se han leído nombres de fichero de ProMods, la cabecera de su mapa y sus límites de cámara.
- **Sitio propuesto:** Atlántico, al oeste de Iberia. Alcañiz en x = -132000, z = 36000. La comarca completa ocupa los sectores X -44 a -30 y Z 3 a 24 (330), sin choques y con 4 sectores (16 km) de separación.
- **Precisión:** 15,6 mm en el extremo (x = -169 km). ProMods ya usa coordenadas de 204 km con esa misma resolución.
- **Mapa mundial:** con ProMods la zona cabe en los límites de cámara (x hasta -210 km). En el juego base el límite es x = -93 km, así que hará falta una definición propia, solo para quien no use ProMods. El GPS cercano no tiene ese límite.
- No he encontrado un límite de tamaño documentado por SCS.

### Enlace
Conexión de ferry entre el puerto de **Valencia**, que ya existe en Iberia, y uno propio (`ba11_puerto`). Son **solo ficheros de definición con nombres propios: no se toca ningún sector de Europa**. Con Europa completa el editor encuentra el destino. ProMods conserva las conexiones de Valencia, pero no se ha probado con él.

### Reloj, cansancio, GPS y pagos
- La escala de tiempo está en la cabecera del mapa, una para todo: **19 fuera de ciudad y 3 en ciudad**. ProMods usa las mismas. No hay forma conocida de poner 1 solo en una zona.
- Con 19, Alcañiz - Gargallo (53 km a 90 km/h, 35 min reales) serían unas **11 horas de juego**, justo el máximo de conducción antes de dormir (660 min en `economy_data.sii`). Con 3, 1 h 46 min.
- **Sin resolver:** ni `CityArea` ni `village_area` han dado escala 3 en nuestra zona (ver arriba).
- Los pagos y la experiencia se definen "por km real" en `economy_data.sii`. Si el juego multiplica los km por la escala, en la zona saldrían inflados. **Sin verificar.**
- **Alternativa:** mapa propio con escala 1, como osm2ets o el mapa FSG. Tiempos correctos, pero sin enlace con Europa. Usaría los mismos sectores.

### Tráfico, velocidad y coche
- **Tipo de vehículo:** existe `car_only` (solo coches, sin remolques) y SCS la usa 14 veces en Iberia. También `no_trucks`. Sin probar cómo afecta al GPS del jugador.
- **Velocidad por tramo:** existen `limit_30`, `limit_40`, `limit_50`, etc. La prueba lleva un `limit_50` en el km norte.
- **Coche:** el mod del BMW para 1.52 se monta en su última partida. Rubén debe confirmar que lo conduce.

### ProMods
La versión para la 1.52 es la **2.72**, y Rubén ya la tiene. La página oficial rechazó la consulta automática (error 403), así que no se ha verificado si sigue descargable. **Conviene guardar una copia de los ficheros.**

## 6. Decisión recomendada
> Los puntos 3 y 4 quedan anulados por la decisión 007: la zona va en su sitio y a la escala del juego.

1. Seguir en **1.52** con TruckLib 0.1.7. No actualizar el juego: rompería la compatibilidad con ProMods 2.72 y con nuestras herramientas.
2. Método mixto: carreteras, relieve y edificios por código; cruces, hitos y retoques en el editor oficial.
3. Zona guardada en el Atlántico, con entradas por carretera desde su sitio real ([enlaces.md](enlaces.md)). Sin barco ni ferry de Valencia.
4. Reloj a escala 3 si se encuentra cómo activarla. Si no, decidir entre aceptar ×19 o un mapa independiente a escala 1.

## 7. Cómo repetirlo
```
.\ba11 -SinInstalar
```
Las pruebas B, C y D de la etapa 0 siguen en `src/generador/Etapa0`; se lanzan con `ba11 pruebaB`, `pruebaC` y `pruebaD`.

## 8. Prueba D: entrada por Zaragoza (preparada, solo "compila")
- **Dónde:** el juego tiene una autovía al sureste de Zaragoza, sin dibujar en el mapa, que se corta en x = -50243, z = 45961, en el hueco del Bajo Aragón. Se alarga 200 m desde ese nodo.
- **Paso sin barco:** el prefab del puerto no contiene ningún disparador de ferry, así que se usa solo el elemento Ferry. **Sin probar.**
- **Inserción:** 4 elementos y 4 nodos añadidos al sector original, 0 perdidos, y la carretera nueva queda unida a la existente. No compatible con ProMods.
- **Reloj:** el juego tiene la acción `slow_time` ("Slow time, auto reset"), que SCS usa en dos polígonos de Iberia. Los 2 km llevan cuatro trozos de 500 m: normal, `slow_time`, normal y ciudad con el país a 0 como las de SCS.
- **Sin comprobar:** si desde Zaragoza se llega conduciendo a esa autovía o hay algo que cierre el paso.

### Resultado de la prueba D (probada por Rubén)
El paso sin barco funciona: aviso, lista de destinos y llegada a la zona 1:1. El tráfico del juego circula por la autovía alargada. Los trozos del reloj no se llegaron a recorrer. Queda descartada por la decisión 007.

## 9. Prueba E: Zaragoza - Alcañiz a la escala del juego (probada por Rubén, recorrido parcial)
- 2.990 m seguidos desde la autovía cortada: 120 m de autovía, pieza de unión `ibe13` y N-232 (44,1 km reales en 2,8 km, contando el enlace).
- 39 elementos añadidos, 0 perdidos. La cadena se recorre entera desde la autovía del juego hasta Alcañiz (-48857, 48337).
- El sector de Alcañiz (-13, 12) existe en Iberia pero está vacío.
- El enlace entre la autovía y el inicio de la N-232 es una curva inventada. La carretera es plana: falta el relieve. Más allá de 120 m a cada lado no hay terreno.
- **Sin comprobar:** cómo se llega desde Zaragoza a la autovía cortada; ProMods.

### Resultado de la prueba E
- **Bien (capturas):** se pasa de la autovía a la N-232 sin salto ni corte; hay tráfico; el GPS dibuja la ruta; límites 90 y 80; el mapa mundial pone Alcañiz al sureste de Zaragoza. Sin cierres del juego. El único error de mapa del registro es el `bre_tra1` de siempre (sin comparar aún con el juego sin mods); salen además errores de imágenes vacías del menú (`ui/driver`, `ui/player_logo`).
- **Mal: montaña atravesada.** SCS rellena el hueco con montañas de fondo (modelo `1143`, `/model2/rock/hills/mountain5.pmd`), 49 en la zona y sus bordes. La N-232 cruza una y por dentro se ven manchas flotando. La más cercana a ese punto es `353583f4638f0000`, en (-49813, 46352), a escala 3. Hay que apartar o quitar las que pisen nuestras carreteras.
- **Error de método:** `corredor` mira el punto central de cada objeto, no su tamaño, y por eso no la detectó.
- **Aspecto de la autovía cortada:** SCS la dejó sin líneas pintadas y fuera del mapa, así que parece decorado. Falta comprobar si se puede llegar a ella desde Zaragoza.
- **Sin recorrer:** la segunda mitad hasta Alcañiz.

### Prueba E, segunda versión (probada por Rubén: "esta perfe")
- **Llegada desde Zaragoza, resuelta en los datos:** la autovía cortada es la continuación de la salida sureste. SCS la cierra con dos elementos: `scheme30` ("direction blocker") y `scheme29` ("invisible wall"), uno por calzada. Se bajan 500 m.
- 13 carreteras y 5 prefabs de ese tramo pasan a verse en el mapa. Las dos carreteras `ibe6` llevan ahora líneas pintadas.
- Tres montañas de fondo apartadas (480, 110 y 440 m), a 60 m o más de nuestra carretera y sin pisar otras.
- En los ficheros de SCS cambian 52 bytes y se añaden 42 elementos; 0 perdidos.
- **Resultado (capturas):** pasa el túnel y el punto donde estaban los muros, y llega al dinosaurio de Alcañiz. El GPS calculó la ruta entera: 86 km y 1 h 15 min al salir. Sin manchas en el cielo. El juego no se cerró solo.

## 10. Cierre de la etapa 0: lo que queda abierto
- **`bre_tra1`:** único error de mapa del registro. Sale también con las pruebas B y C, y no menciona nada nuestro. Falta verlo con el juego sin nuestros mods para descartarlo del todo.
- **Vuelta de Alcañiz a Zaragoza:** el muro de ese sentido está quitado en los datos, pero las capturas no muestran a nadie recorriéndolo.
- **Sin probar:** ProMods, encargos y pagos, FPS, reloj dentro de Alcañiz, coche BMW.
- **DLC:** solo se ha probado con todos los DLC instalados, no con juego base + Iberia.
