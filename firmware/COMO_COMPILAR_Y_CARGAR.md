# Cómo compilar y cargar el firmware

## Lo que se necesita
- **Arduino IDE 2.x** (arduino.cc/en/software).
- Placas **esp32 de Espressif**: en Archivo → Preferencias → "URLs adicionales" pegar
  `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
  y después Herramientas → Placa → Gestor de placas → instalar **esp32 (Espressif Systems)**.
- Biblioteca **"Adafruit ST7735 and ST7789 Library"** (Gestionar bibliotecas; aceptar instalar también **Adafruit GFX**).
- Un cable USB-C **de datos**.

## Archivos
| Archivo | Qué hace |
|---|---|
| [`PALPER_mando/PALPER_mando.ino`](PALPER_mando/PALPER_mando.ino) | Programa del mando: joystick USB, modo prueba y destellos |
| [`PALPER_mando/pines.h`](PALPER_mando/pines.h) | **Todos los pines de la placa** (un solo lugar) |
| [`PC/luces_sonido.py`](PC/luces_sonido.py) | Programa del PC que escucha el audio del juego y manda los destellos |
| [`GUIA_PRUEBA.md`](GUIA_PRUEBA.md) | Prueba paso a paso de los 12 botones y de los destellos |

## Configuración (menú Herramientas)
| Opción | Valor |
|---|---|
| Placa | **ESP32S3 Dev Module** |
| USB Mode | **USB-OTG (TinyUSB)** |
| USB CDC On Boot | **Enabled** |
| Flash Size | **16MB** |
| PSRAM | **OPI PSRAM** |

## Cargar
1. Abrir `PALPER_mando/PALPER_mando.ino` (la carpeta debe llamarse igual que el archivo y contener `pines.h`).
2. Conectar el cable al USB de la placa que dice **"COM"** y elegir ese puerto en Herramientas → Puerto.
3. Apretar **Subir (→)**. Si se queda en "Connecting…", mantener apretado **BOOT** hasta que empiece.
4. Cambiar el cable al USB que dice **"USB"**: la pantalla muestra el **modo prueba** con los 12 botones.

## Usar
- **START + MENU por 1,5 s**: cambia entre modo prueba y modo juego.
- **Joystick:** Windows lo reconoce solo (`joy.cpl` → "Mando PALPER").
- **Destellos** (solo Windows):
  ```
  pip install pyaudiowpatch pyserial numpy
  python PC/luces_sonido.py          (con el juego sonando)
  python PC/luces_sonido.py --demo   (prueba sin audio)
  ```
  Ajustes: `--sensibilidad 4` (más destellos) · `--sensibilidad 9` (menos) · `--umbral -30` (también sonidos medianos).
- **Ejecutable sin Python:** `pip install pyinstaller` y `pyinstaller --onefile --name Luces_PALPER PC/luces_sonido.py` → `dist/Luces_PALPER.exe`.

## Problemas comunes
| Síntoma | Solución |
|---|---|
| `BleGamepad.h` / errores de NimBLE | No se usa Bluetooth: usar este firmware, que no lo necesita |
| Error "Cambia Herramientas -> USB Mode…" | Poner USB Mode en **USB-OTG (TinyUSB)** |
| Pantalla al revés o de lado | Cambiar `ROTACION_PANTALLA` (0, 1, 2 o 3) |
| Colores invertidos | Cambiar `INVERTIR_COLORES` a `true` |
| "No encontré el mando" en `luces_sonido.py` | El cable debe ir al USB que dice **"USB"**; revisar con `python -m serial.tools.list_ports -v` |
