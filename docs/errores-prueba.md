# Errores vistos por Rubén en el juego

Prueba del 2026-12-29, en BMW, de Zaragoza a Alcañiz. Rubén pidió apuntarlos y corregirlos todos juntos al final.
Capturas (fuera de git): `C:/Users/Ruben/ets2-mcp/data/ba11juego/fotos/ruben_v0*`.

| N.º | Versión | Dónde | Qué pasa | Causa | Estado |
|---|---|---|---|---|---|
| 1 | 0.2.0 | Zaragoza y su salida (-49568, 44623) | Matorrales en el aire y coche clavado | Losetas grandes de terreno por encima de lo de SCS | Corregido en 0.2.1. Rubén ha visto limpia la calle; el punto del atasco, sin repetir |
| 2 | 0.2.1 | Rampa de la ciudad a la N-232 (-50108, 45110) | Flechas amarillas, no deja pasar | Bloqueos de SCS sin quitar | Corregido en 0.2.2. Rubén ha pasado por la rampa; la de vuelta, sin probar |
| 3 | 0.2.2 | Curva a la derecha de la autovía antes de la N-232, 11:34 (tramo `ibe6` entre -50319, 45480 y -50243, 45961; punto exacto por medir) | Arbolado y terreno cruzan los dos carriles; el coche y el tráfico se paran | Por confirmar. Sospecha: `solapes.py` y `bajo_scs` miden la recta entre los dos nodos y no la curva real de la carretera | **Pendiente** |
