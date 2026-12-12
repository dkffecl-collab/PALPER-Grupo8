# DECISIONES — PALPER (Grupo 8)

Cada decisión con el **requisito** que la origina (ver la tabla de requisitos en el [README](README.md#2-requisitos)) y la **evidencia** que la respalda dentro de este repositorio.

Detalle técnico completo de las decisiones de la PCB (coordenadas, supuestos D-01 a D-06 y cambios C-01 a C-12): [`hardware/especificacion/DECISIONES_PCB_detalle.md`](hardware/especificacion/DECISIONES_PCB_detalle.md).

## Hardware

| # | Decisión | Requisito | Evidencia |
|---|---|---|---|
| H1 | El ESP32-S3 N16R8 va **enchufado en dos sockets 1×22**, no soldado | R3 modular, R5 fácil de montar (se puede reemplazar el módulo) | [`ESPECIFICACION.md` §2](hardware/especificacion/ESPECIFICACION.md), [`3d_bottom.png`](hardware/verificacion/3d_bottom.png) |
| H2 | Botones conectados con **JST XH** (J3, J4: 5 pines; J5, J6: 2; J7: 4) | R3 modular: se cambian botones sin soldar | [`BOM.csv`](hardware/BOM.csv), [`3d_top.png`](hardware/verificacion/3d_top.png) |
| H3 | Pantalla IPS SPI de 7 pines en **socket hembra 1×07** (J15) | R2 pantalla de luces, R3 modular | [`netlist.csv`](hardware/netlist.csv) (redes LCD_*) |
| H4 | **Sin regulador propio**: 3V3 y GND salen del módulo | R4 solo USB | [`netlist.csv`](hardware/netlist.csv) (+3V3 en J1.1 / J1.2) |
| H5 | **Solo componentes THT**, placa de 2 capas | R5 soldar a mano | [`BOM.csv`](hardware/BOM.csv) |
| H6 | **GPIO reasignados** para que todas las señales vayan en la capa de arriba, **sin vías** | R5 fabricación simple y robusta | [`F_Cu.svg`](hardware/verificacion/F_Cu.svg): 0 vías, 421 mm de pista (la v1.0 tenía 9 vías y 898 mm) |
| H7 | Se **evitan los GPIO delicados**: arranque (0, 3, 45, 46), TX/RX, USB nativo (19, 20), PSRAM (35–37) y LED (48) | R1 botones confiables | [`pines.h`](firmware/PALPER_mando/pines.h), detalle C-05 |
| H8 | **J2.2 (TX) queda sin conectar**. En la v1.0 estaba unido a GND | R4 seguridad: era un cortocircuito | [`CAMBIOS.md`](hardware/CAMBIOS.md) |
| H9 | **Plano de GND continuo** en la capa de abajo | Señales limpias, sin cortes en el retorno | [`B_Cu.svg`](hardware/verificacion/B_Cu.svg) |
| H10 | Pistas de **0,40 mm para 3V3** y **0,25 mm para señales** | R5 reglas de JLCPCB | `PCB_PALPER.kicad_pro`, detalle C-08 |
| H11 | Reglas DFM de JLCPCB escritas en el proyecto (anillo, borde, texto) | R5 | [`drc.rpt`](hardware/verificacion/drc.rpt): 0 violaciones |
| H12 | Contorno 99 × 44 mm, esquinas r = 2,5 mm, 4 agujeros M3 exactos | R6 calce en la carcasa | [`PCB_PALPER.step`](cad/pcb/PCB_PALPER.step) |

## Firmware y software

| # | Decisión | Requisito | Evidencia |
|---|---|---|---|
| F1 | Botones con **INPUT_PULLUP** interno, sin resistencias en la placa | R1, R5 menos componentes | [`pines.h`](firmware/PALPER_mando/pines.h); prueba 12/12 en [`BRING_UP.md`](hardware/bring-up/BRING_UP.md) |
| F2 | El mando se presenta como **joystick USB (HID, TinyUSB)** | R1: el PC lo reconoce sin instalar drivers | `joy.cpl` muestra "Mando PALPER" |
| F3 | **Modo prueba** en la pantalla: cada botón se pinta al apretarlo y cuenta "OK x/12" | R1: verificar sin depender del PC | [`GUIA_PRUEBA.md`](firmware/GUIA_PRUEBA.md) |
| F4 | Las luces se disparan desde el **PC, que escucha el audio del juego** (loopback de Windows), y no con un micrófono en el mando | R2: reacciona solo al juego y no al ruido de la sala; no agrega hardware | [`luces_sonido.py`](firmware/PC/luces_sonido.py) |
| F5 | Un destello se dispara cuando el volumen **sube 6 dB sobre el promedio de ~2 s** y pasa de **−25 dB**, con **150 ms** de espera entre destellos | R2: destellar con golpes, no con la música de fondo | Prueba simulada (fondo sin destellos, golpe con 1 destello) + prueba con el juego |
| F6 | El aviso viaja por el **mismo cable USB** como puerto serie (`L<nivel>`) | R4 un solo cable | [`PALPER_mando.ino`](firmware/PALPER_mando/PALPER_mando.ino) |
| F7 | El firmware **crea siempre el puerto serie USB**, aunque "USB CDC On Boot" quede apagado | Robustez: error encontrado en el bring-up | [`CAMBIOS.md`](hardware/CAMBIOS.md#firmware) |
| F8 | La **orientación de la pantalla se corrige por software** (rotación 180°) y no rehaciendo la placa | La pantalla quedó montada al revés | [`BRING_UP.md`](hardware/bring-up/BRING_UP.md) |
| F9 | Todos los pines en un solo archivo, **`pines.h`** | Mantener el firmware igual que la placa | [`pines.h`](firmware/PALPER_mando/pines.h) |

## Diseño, CAD y experiencia

| # | Decisión | Requisito | Evidencia |
|---|---|---|---|
| D1 | Módulos intercambiables: la cruceta y los botones van en **jaulas** con tapa (piezas 3–6) que se sacan sin desarmar el mando | Modularidad: cambiar una pieza sin cambiar todo el mando | [`cad/README.md`](cad/README.md), [`Presentación`](docs/Presentacion_PALPER_Grupo8.pdf) |
| D1b | *PENDIENTE: forma del mando y agarre* | | [`/cad`](cad), [`/experiencia`](experiencia) |
| D2 | Carcasa y piezas en **PLA impreso en 3D**, paleta blanco + negro | Costo bajo y piezas fáciles de reimprimir y reemplazar |  [`FICHA_CMF.md`](cad/FICHA_CMF.md) |
| D3 | *PENDIENTE: holguras de encaje elegidas con la probeta* | | [`PROBETA_Y_HOLGURAS.md`](cad/probeta/PROBETA_Y_HOLGURAS.md) |
| D4 | *PENDIENTE: cambios hechos por lo que encontraron las 5 personas* | | [`HALLAZGOS.md`](experiencia/HALLAZGOS.md) |
| D5 | Costo objetivo **$20.000 CLP** por unidad y precio **$29.990 CLP** (margen bruto preliminar 33 %); la ESP32 es cerca de la mitad del costo | Mando accesible frente a los personalizables caros | [`Presentación`](docs/Presentacion_PALPER_Grupo8.pdf) |
