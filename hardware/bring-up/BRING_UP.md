# Bring-up — PALPER v1.1

Puesta en marcha de la placa real: qué se midió, cómo y qué resultó. Las fotos macro van en [`fotos/`](fotos).

## 1. Verificación del diseño (antes de fabricar)

| Prueba | Herramienta | Resultado | Evidencia |
|---|---|---|---|
| ERC (reglas eléctricas del esquemático) | KiCad 9 | 0 errores, 0 avisos | [`erc.rpt`](../verificacion/erc.rpt) |
| DRC (reglas de la placa) | KiCad 9 | 0 violaciones, 0 pads sin conectar | [`drc.rpt`](../verificacion/drc.rpt) |
| Paridad esquemático ↔ PCB | KiCad | 0 diferencias | [`DECISIONES_PCB_detalle.md`](../especificacion/DECISIONES_PCB_detalle.md) |
| Pinout del módulo vs serigrafía real | Comparación visual con el módulo | Coincide | README de la v1.1 |
| Separación entre filas del módulo (24,5 mm) | Pie de metro | Coincide | *PENDIENTE: foto midiendo* |

## 2. Mediciones eléctricas (placa soldada)

Medir **sin** la pantalla ni los botones conectados, con el ESP32 enchufado y el USB conectado.

| # | Qué se mide | Dónde | Esperado | Medido | OK |
|---|---|---|---|---|---|
| M1 | Corto entre 3V3 y GND (USB **desconectado**, multímetro en continuidad) | J15.2 ↔ J15.1 | No pita | *PENDIENTE* | ☐ |
| M2 | Voltaje de alimentación de la pantalla | J15.2 (+) ↔ J15.1 (−) | 3,3 V ± 0,1 | *PENDIENTE* | ☐ |
| M3 | Continuidad de GND de cada conector | J3.5, J4.5, J5.2, J6.2, J7.4 ↔ J15.1 | Pita | *PENDIENTE* | ☐ |
| M4 | Voltaje en un pin de botón, suelto | J3.1 ↔ GND | ≈ 3,3 V (pull-up) | *PENDIENTE* | ☐ |
| M5 | Voltaje en un pin de botón, apretado | J3.1 ↔ GND | ≈ 0 V | *PENDIENTE* | ☐ |
| M6 | Consumo total por USB (opcional, con medidor USB) | Cable USB | *PENDIENTE* | *PENDIENTE* | ☐ |

## 3. Prueba funcional de los 12 botones (01-12-2026)

**Método:** con solo 4 botones en un protoboard, se probaron las 12 entradas en **3 rondas**, moviendo 5 cables dupont (4 señales + GND) entre los conectores. El firmware en **modo prueba** pinta en la pantalla cada botón que funciona y lleva el conteo.

| Ronda | Conector | Botones | Resultado |
|---|---|---|---|
| 1 | J3 | Arriba, Abajo, Izquierda, Derecha | ✅ 4/4 |
| 2 | J4 | A, B, X, Y | ✅ 4/4 |
| 3 | J5, J6, J7 | Bumper L, Bumper R, Start, Menu | ✅ 4/4 |
| | | **Total** | **✅ 12/12 "TODOS OK"** |

## 4. Pantalla y destellos

| Prueba | Resultado | Acción |
|---|---|---|
| La pantalla enciende y dibuja | ✅ | — |
| Orientación | ❌ Salía girada 180° | Corregido por software: `ROTACION_PANTALLA = 2` (firmware v2.1) |
| El PC encuentra el puerto serie del mando | ❌ "No ports found" | Firmware v2.2: el puerto serie USB se crea siempre |
| Destellos de prueba (`luces_sonido.py --demo`) | ✅ | — |
| Destellos con el sonido del juego | ✅ | — |

## 5. Fotos macro

Guardar en [`fotos/`](fotos) con estos nombres:

| Archivo | Qué muestra |
|---|---|
| `01_placa_top.jpg` | Placa soldada, cara de arriba |
| `02_placa_bottom.jpg` | Cara de abajo con los sockets del ESP32 |
| `03_soldaduras_macro.jpg` | Soldaduras de cerca (se ve que no hay puentes) |
| `04_medicion_3v3.jpg` | Multímetro midiendo 3,3 V en J15 |
| `05_prueba_12_ok.jpg` | Pantalla mostrando "TODOS OK 12/12" |
| `06_destello.jpg` | Pantalla en pleno destello |
