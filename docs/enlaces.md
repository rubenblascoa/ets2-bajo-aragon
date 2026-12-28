# Enlaces entre el Bajo Aragón y el mapa de ETS2

> **Desde la decisión 007:** las seis carreteras se unen directamente, a la escala del juego. Ya no hay pasos ni zona aparte; lo que se diga abajo de eso queda anulado.

Decisión de Rubén ([decisiones.md](decisiones.md), 006): cada carretera que sale de la comarca lleva a su destino real en el mapa del juego, y al revés. Dentro, territorio único y continuo a 1:1.

![Entradas](enlaces.png)

| N.º | Carretera real | Lleva a | Dónde engancha en el juego (propuesta) |
|---|---|---|---|
| 1 | N-232 por Híjar | Zaragoza | autovía cortada al sureste de Zaragoza (-50243, 45961) |
| 2 | N-211 por Caspe | Lleida | autopista Zaragoza - Lleida |
| 3 | N-420 por Calaceite | Tarragona | oeste de Tarragona |
| 4 | N-232 por Monroyo | costa (Vinaròs) | autopista entre Tarragona y Castellón |
| 5 | N-211 por Gargallo | Teruel | autovía Zaragoza - Teruel |
| 6 | A-226 por Cantavieja | Teruel | Teruel |

Las seis carreteras están en los datos de OSM descargados. Los destinos y los puntos de enganche hay que revisarlos uno a uno antes de construir.

## Cómo funcionaría
- **En el juego:** un ramal corto con señales sale de la carretera existente hacia el hueco del Bajo Aragón, que en ETS2 está vacío de carreteras.
- **Al final del ramal:** un paso con el mismo sistema que el ferry (probado Bajo Aragón - Valencia), sin barco.
- **Al otro lado:** se sale por la misma carretera, en el borde de la zona 1:1. A la vuelta, igual.

## Límites conocidos
- En cada borde hay que confirmar el paso y hay una carga corta. No conozco una forma de cruzar sin ella.
- En el mapa del mundo la zona 1:1 se dibuja donde está guardada, no en su hueco.
- Los ramales caen en sectores que ya existen en el juego y que ProMods también trae: hará falta un paquete de enlaces para el juego base y otro para ProMods. El ferry de Valencia, que no tocaba sectores, se ha quitado.

## Por comprobar
- Que el sistema de ferry funcione con otro prefab que no sea un barco.
- Que el GPS y los encargos calculen rutas a través de estos pasos.
