# Prueba de los servicios de Alcañiz (v0.3.3, juego aislado, 2027-01-01)

Con `scripts/replica/servir.sh`. Es una prueba de Claude en la carpeta aislada; **falta que Rubén lo pruebe**.

| Servicio | Resultado |
|---|---|
| Taller de la avenida de Zaragoza | Ofrece reparar |
| Taller de la ronda sur | Ofrece reparar |
| Garaje | A la venta por 180.000 €; Intro pide confirmación. No se ha llegado a comprar |
| Logística Atlântica | Ofrece trabajos |
| Domdepo (almacén de materiales) | Ofrece trabajos |
| SuperCesta | En la v0.3.3 no los ofrecía: un remolque empujaba al camión. Corregido en la v0.3.4: ofrece trabajos |
| Aparcamiento de camiones | No ofrece dormir. El aparcamiento de SCS usado de control tampoco, ni descansado ni cansado, con el motor apagado o encendido. **Sin aclarar: probarlo conduciendo** |
| Noche | Farolas, escaparates y ventanas encendidos en tres avenidas; de 34 a 60 FPS en la foto |

## v0.3.6 (juego aislado, 2027-01-02)

| Servicio | Resultado |
|---|---|
| Empresa del paddock de MotorLand | Ofrece trabajos a Logística Atlântica y SuperCesta, con ruta de 76 km en el GPS |
| Plazas de dormir de MotorLand | Tenían coches encima: corregido. Tampoco ofrecen dormir aquí, igual que la de SCS |
| Lluvia (`g_set_weather 1`) | La calzada se moja y empieza a llover en la ciudad y el circuito; sin errores nuevos |
| Aceptar un trabajo | El perfil de `-preview` no deja hasta acabar su «primera entrega» |

Sin probar, y solo puede hacerlo Rubén en su partida: una entrega completa con remolque largo, dormir y comprar el garaje.
