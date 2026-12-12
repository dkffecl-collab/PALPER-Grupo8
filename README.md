# PALPER · Mando modular — Grupo 8

Mando de juego tipo SNES que se conecta por USB a un PC. Un ESP32-S3 lee 12 botones, se presenta al PC como **joystick USB** y controla una **pantalla IPS de 240×240** que lanza **destellos de luz cuando el juego tiene un sonido fuerte**. Los botones y la pantalla se enchufan a la placa con conectores, así se pueden cambiar sin soldar (modularidad).

![Placa PALPER, cara superior](hardware/verificacion/3d_top.png)

**Estado (diciembre 2026):** PCB fabricada y verificada · 12/12 botones funcionando · pantalla funcionando · destellos con el sonido funcionando.

---

## 1. Perfil del producto

| | |
|---|---|
| **Qué es** | Mando modular para jugar en PC, con una pantalla que reacciona al sonido del juego |
| **Para quién** | Jugadores de PC que quieren un mando personalizable (botones y módulos intercambiables) |
| **Qué lo hace distinto** | Botones enchufables (no soldados) y pantalla que "siente" el juego: destella con explosiones, golpes y música fuerte |
| **Conexión** | Un cable USB-C al PC. No necesita batería ni fuente externa |
| **Equipo** | Grupo 8 — Santos Daniel Erminy H. · Benjamín Diego Lagomarsino · Sebastián Ramírez Mozo · Aníbal Ignacio Rivas Henríquez |

## 2. Requisitos

| # | Requisito | Cómo se cumple | Estado |
|---|---|---|---|
| R1 | Los 12 botones deben funcionar y el PC debe reconocerlos | Firmware como joystick USB (TinyUSB) + pull-up interno en cada botón | ✅ Probado 12/12 |
| R2 | La pantalla lanza luces cuando el juego tiene un sonido fuerte | Programa del PC escucha el audio y manda un aviso por USB; el mando hace el destello | ✅ Probado |
| R3 | Botones y pantalla modulares (se enchufan, no se sueldan) | Conectores JST XH y socket hembra 1×07 en la placa | ✅ |
| R4 | Se alimenta solo por el USB del PC | Sin regulador propio: 3V3 y GND salen del módulo ESP32 | ✅ |
| R5 | Placa fácil de soldar a mano | Solo componentes THT, 2 capas, reglas DFM de JLCPCB | ✅ |
| R6 | Placa de 99 × 44 mm con 4 agujeros M3 | Contorno y agujeros en coordenadas exactas | ✅ |

Especificación completa de la placa: [`hardware/especificacion/ESPECIFICACION.md`](hardware/especificacion/ESPECIFICACION.md).

## 3. Pinout

Fuente única: [`firmware/PALPER_mando/pines.h`](firmware/PALPER_mando/pines.h) (sale de [`hardware/netlist.csv`](hardware/netlist.csv)).

| Función | GPIO | Pin del módulo | Conector de la placa |
|---|---|---|---|
| Arriba / Abajo / Izquierda / Derecha | 5 / 6 / 7 / 15 | J1.5 – J1.8 | J3.1 – J3.4 (J3.5 = GND) |
| A / B / X / Y | 16 / 11 / 12 / 13 | J1.9, J1.17 – J1.19 | J4.1 – J4.4 (J4.5 = GND) |
| Bumper L / Bumper R | 4 / 14 | J1.4 / J1.20 | J5.1 / J6.1 (pin 2 = GND) |
| Start / Menu | 39 / 38 | J2.9 / J2.10 | J7.1 / J7.2 (J7.3 libre, J7.4 = GND) |
| Pantalla SCL / SDA / RES / DC / BLK | 17 / 18 / 8 / 9 / 10 | J1.10, 11, 12, 15, 16 | J15.3 – J15.7 (J15.1 GND, J15.2 3V3) |

Todos los botones cierran a **GND** y se leen con `INPUT_PULLUP`. **El pin 1 de cada conector** tiene un triángulo ▷ en la serigrafía y pad cuadrado.

## 4. Bring-up (puesta en marcha)

Resumen de las pruebas hechas con la placa real. Detalle, mediciones y fotos en [`hardware/bring-up/BRING_UP.md`](hardware/bring-up/BRING_UP.md).

1. ERC y DRC en KiCad con **0 errores** ([`hardware/verificacion`](hardware/verificacion)).
2. Placa soldada y módulo ESP32 enchufado en los sockets J1 / J2.
3. Prueba de los 12 botones con 4 botones en protoboard, en 3 rondas (J3, J4, y J5 + J6 + J7): **12/12 OK**.
4. Pantalla: funciona; se corrigió la orientación por software (rotación 180°).
5. Destellos con el sonido del juego: **OK**.

## 5. Montaje

Todo es THT (agujero pasante), se suelda a mano. Orden recomendado, de lo más bajo a lo más alto:

1. **Sockets J1 y J2 (1×22)** — van en la **cara de abajo**. Soldar un pin de cada extremo, revisar que queden rectos, y después el resto.
2. **Conectores JST XH** J3, J4 (5 pines), J5, J6 (2 pines) y J7 (4 pines) — cara de arriba. Revisar el triángulo del pin 1.
3. **Socket de la pantalla J15 (1×07)** — cara de arriba.
4. Enchufar el **ESP32-S3** en J1/J2 con el **USB hacia el lado marcado** en la serigrafía de abajo (B.SilkS: "pin 1 / antena / USB").
5. Cablear los botones: cada botón entre **su pin** y el **GND** de su conector (ver pinout).
6. Fijar la placa a la carcasa con 4 tornillos M3.

Lista de materiales: [`hardware/BOM.csv`](hardware/BOM.csv) (placa) y [`hardware/BOM_completo.csv`](hardware/BOM_completo.csv) (todo el mando).

## 6. Carga del firmware

Guía completa: [`firmware/COMO_COMPILAR_Y_CARGAR.md`](firmware/COMO_COMPILAR_Y_CARGAR.md).

1. Arduino IDE + placas **esp32 (Espressif)** + biblioteca **Adafruit ST7735 and ST7789** (con Adafruit GFX).
2. Herramientas: **ESP32S3 Dev Module**, **USB Mode: USB-OTG (TinyUSB)**, **USB CDC On Boot: Enabled**, Flash 16MB, PSRAM OPI.
3. Subir `firmware/PALPER_mando/PALPER_mando.ino` por el USB **"COM"**.
4. Usar el mando por el USB **"USB"**. Para las luces: `python firmware/PC/luces_sonido.py`.

---

## Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| [`/hardware`](hardware) | Proyecto KiCad, paquete de producción (Gerbers + taladros), BOM, [`CAMBIOS.md`](hardware/CAMBIOS.md), bring-up con mediciones y fotos |
| [`/firmware`](firmware) | Código del mando con archivo de pines, programa de luces para el PC, cómo compilar y cargar, video |
| [`/cad`](cad) | Fusion 360, STEP de la PCB, STL por pieza, probeta y holguras, ficha CMF y render |
| [`/experiencia`](experiencia) | Perfil de las 5 personas, tiempos y errores, fotos de agarre, hallazgos y antes/después |
| [`/docs`](docs) | Presentación en PDF ([`Presentacion_PALPER_Grupo8.pdf`](docs/Presentacion_PALPER_Grupo8.pdf)) |
| [`DECISIONES.md`](DECISIONES.md) | Cada decisión con el requisito que la origina y su evidencia |
