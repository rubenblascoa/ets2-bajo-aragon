<!-- Mensaje 2 de Rubén (2026-12-28), texto íntegro. Solo se han unido las líneas
cortadas por el PDF, quitado los números de página y añadido formato Markdown. No editar: los cambios van en docs/decisiones.md. -->

# Estándar de calidad del mod

Este es el estándar de calidad del mod. Guárdalo en docs/estandar-calidad.md, enlázalo en CLAUDE.md y aplícalo en todas las etapas a partir de la 4. No empieces todavía ninguna etapa.

## OBJETIVO DE CADA VERSIÓN
- v1.0: casi al detalle. Un vecino reconoce cada sitio y no encuentra errores importantes de forma, posición o color.
- v2.0: perfeccionismo. En una prueba ciega, a la gente le cuesta distinguir la captura de la foto real.

La v1 se termina y se entrega entera antes de tocar la v2.

## PRIORIDAD CUANDO NO SE PUEDE TODO
1. Que funcione
2. Que vaya fluido
3. Forma y proporción
4. Color y material
5. Detalle pequeño

Un detalle que baja los FPS por debajo del límite se quita o se rehace.

## QUÉ SIGNIFICA 1:1
- En kilómetros: si entre dos puntos hay 5,3 km reales, en el juego hay 5,3 km. Error máximo del 1 % en distancias y de 2 m en la posición de cruces, señales y edificios. Mídelo con un script.
- En detalle: cada elemento real visible desde la carretera tiene el suyo en el juego, en su sitio y con su tamaño. Nada de relleno genérico donde hay algo concreto.
- Edificios: uno por uno, con planta y altura reales sacadas de Catastro, LiDAR y OpenStreetMap. Verifica licencia y fecha de cada fuente.
- Señales, farolas, árboles singulares, muros y quitamiedos: según el inventario, no a ojo.
- Lo que no se ve desde ninguna carretera transitable no se construye.
- Si falta un dato, se marca "sin verificar". No se inventa.

## CARRETERA (v1)
- Ancho de carril, arcén, peralte aparente y rasante según la vía real.
- Marcas viales correctas: continua, discontinua, cebreados, flechas, cedas y stops. Desgaste distinto en rodadas, curvas y cruces.
- Asfalto con variación: parches, grietas selladas, juntas de puente, gravilla en el borde. Nada de una sola textura repetida.
- Cunetas, bordillos, caños, bionda con su inicio y final, hitos de arista, paneles de curva y puntos kilométricos.
- Señal correcta en su sitio, a su altura y orientada al conductor.

## TERRENO Y VEGETACIÓN (v1)
- Relieve desde elevaciones reales. Sin escalones, huecos ni texturas estiradas en taludes.
- Al menos 4 materiales de suelo mezclados por zona, con transición irregular.
- Olivares en marco de plantación real, secano con lindes y ribazos, ribera densa junto al agua y pinar en ladera.
- Tamaño, giro e inclinación variados. Ninguna repetición visible desde la cabina.
- Fondo lejano creíble en todas las direcciones, sin ver el final del mapa.

## EDIFICIOS (v1)
- Hitos: modelo propio con volumen, huecos, cornisas, tejado y materiales verificados con foto.
- Primera línea de carretera: altura, color, número de plantas y tipo de tejado reales, con balcones, persianas, canalones, antenas, cables y toldos.
- Calles interiores: también edificio por edificio, con planta, altura, color y tipo de tejado reales, y menos detalle pequeño que la primera línea en la v1.
- Solo es silueta lo que se ve de lejos y no tiene ninguna vía abierta al lado.
- Ninguna fachada idéntica a menos de 100 m de otra.
- Suciedad en zócalos, bajo las cornisas y en las juntas. Nada parece nuevo si no lo es.

## VIDA Y AMBIENTE (v1)
- Coches aparcados, contenedores, bancos, farolas, vallas, terrazas, maquinaria agrícola y gente donde tenga sentido.
- Noche: farolas con el color real, ventanas encendidas a trozos, castillo iluminado y gasolineras visibles de lejos.
- Sonido según el sitio: pueblo, polígono, río, monte y viento.

## TEXTURAS Y MODELOS
- Formatos, tamaños y materiales que admita el motor. Compruébalo en la documentación de SCS.
- Densidad de textura coherente entre objetos vecinos. Mide primero la del DLC Iberia y úsala como mínimo.
- Sin sombras ni luces pintadas en la textura base.
- Cada modelo con LOD, colisión simple y nombre según una convención fija.

## OPTIMIZACIÓN DESDE EL PRIMER DÍA
- Antes de la Etapa 4 anota mi CPU, GPU, RAM, resolución y ajustes gráficos.
- Mide FPS medios, 1 % más bajo, memoria de vídeo y tiempo de carga en 3 ciudades del DLC Iberia. Esa es la referencia.
- Límites iniciales, a revisar con datos: FPS medios como mucho un 10 % por debajo de la referencia, 1 % más bajo como mucho un 15 %, y sin tirones al cambiar de zona.
- Presupuesto por escena de triángulos, materiales, texturas y objetos, sacado de medir escenas del juego. No te inventes las cifras.
- Reutiliza y agrupa materiales y texturas. Distancias de dibujado por tipo de objeto. No se dibuja lo que nunca se ve desde la carretera.
- Toda versión lleva su medición en docs/metricas.md. Si empeora, se arregla antes de seguir.

## PUNTUACIÓN POR ZONA
De 0 a 5 en: forma, proporción, material, terreno, vegetación, señalización, luz, vida, sonido y rendimiento.
- v1.0: media de 4 y ningún apartado por debajo de 3.
- v2.0: media de 4,8 y ningún apartado por debajo de 4.

Tú propones la nota con pruebas y la nota final la pongo yo. No te pongas buena nota sin una captura que la justifique.

## RESPONDE CON
1. Qué puntos no ves viables en el motor de ETS2, y por qué.
2. Qué necesitas de mí para medir y para hacer las comparativas.

Después espera a la Etapa 0.
