# CAMBIOS — PALPER

Historial de versiones de la placa y del firmware, con el motivo de cada cambio.

## Hardware

### v1.1 (octubre 2026) — rediseño completo de la v1.0

La v1.0 se hizo con otra herramienta y tenía errores graves. Cifras medidas con `pcbnew` sobre los archivos originales.

| | v1.0 | v1.1 | Motivo |
|---|---|---|---|
| Esquemático | Vacío (la verificación "pasaba" porque no tenía con qué comparar) | Completo, ERC 0, paridad 0 | Poder verificar la placa contra el circuito |
| J2.2 (TX del módulo) | **Cortocircuito a GND** | Sin conectar | Error grave: la salida serie quedaba unida a masa |
| Plano de masa | En la capa de arriba | Capa de abajo, un solo polígono continuo | Retorno limpio para las señales |
| Vías | 9 | 0 | Más simple y robusta de fabricar |
| Pistas en la capa de abajo | 7 redes (cortaban el plano) | Solo refuerzos de GND | No cortar el plano de masa |
| Largo total de pistas | 898 mm | 421 mm | GPIO reasignados para rutear sin cruces |
| Ancho 3V3 / señales | 0,20 / 0,20 mm | 0,40 / 0,25 mm | Reglas de JLCPCB y margen de corriente |
| Contorno | 98,6 × 43,1 mm, esquinas rectas | 99 × 44 mm, r = 2,5 mm | Calce exacto en la carcasa |
| Agujeros M3 | 0,5 mm fuera de su coordenada | En la coordenada exacta | Calce con los postes de la carcasa |
| Huellas bloqueadas | 0 | 12 | Que no se muevan por error |
| Pantalla RES / DC / BLK | Salían de la otra fila del módulo | IO8 / IO9 / IO10, justo bajo J15 | Evitar cruzar la placa |
| Formato | KiCad 10 parcial | KiCad 9 (abre en 9 y 10) | Compatibilidad con los computadores del curso |

Paquete enviado a fabricar: [`produccion/PCB_PALPER_JLCPCB.zip`](produccion/PCB_PALPER_JLCPCB.zip).

### Pendiente para una v1.2 (encontrado en el bring-up)

- La pantalla queda **girada 180°** con la forma en que se monta. Hoy se corrige por software (`ROTACION_PANTALLA = 2`). En una próxima versión se puede invertir J15.
- *PENDIENTE: agregar aquí lo que encuentren al montar en la carcasa.*

## Firmware

| Versión | Fecha | Cambios | Motivo |
|---|---|---|---|
| v1 | 20-11-2026 | Joystick USB con los 12 botones, pines de la placa | Primera prueba del mando |
| v2 | 01-12-2026 | **Modo prueba** en la pantalla (12 botones, conteo "OK x/12") y **modo juego** con destellos; programa `luces_sonido.py` para el PC | Requisitos R1 y R2 |
| v2.1 | 01-12-2026 | Pantalla girada 180° (`ROTACION_PANTALLA`) | En el bring-up la imagen salía al revés |
| v2.2 | 01-12-2026 | El puerto serie USB se crea **siempre** | En el bring-up el PC no veía el puerto serie y los destellos no llegaban |
| v2.3 | 11-12-2026 | Pines movidos a **`pines.h`** | Un solo lugar para los pines, igual que la placa |
