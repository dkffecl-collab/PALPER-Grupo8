# PALPER v2 — Guía para probar el mando

Dos cosas que tienen que funcionar:
1. **Los 12 botones** (y que el PC los reconozca como joystick).
2. **La pantalla lanza luces** cuando el juego tiene un sonido fuerte.

---

## Paso 1 · Subir el firmware

1. Abrir `PALPER_mando/PALPER_mando.ino` en Arduino IDE.
2. **Gestionar bibliotecas** → instalar **"Adafruit ST7735 and ST7789 Library"** (acepta instalar también **"Adafruit GFX"**).
3. **Herramientas**:
   - Placa: **ESP32S3 Dev Module**
   - USB Mode: **USB-OTG (TinyUSB)**
   - USB CDC On Boot: **Enabled**
   - Flash Size: **16MB**
   - PSRAM: **OPI PSRAM**
4. Conectar el cable al USB que dice **"COM"** y subir (flecha →). Si se queda en "Connecting…", mantener **BOOT** apretado hasta que empiece a subir.
5. Cambiar el cable al USB que dice **"USB"**. Ese es el que se usa como mando.

**Si la pantalla queda negra o con colores raros:**
- Colores invertidos (lo negro se ve blanco): en el código cambiar `INVERTIR_COLORES` a `true`.
- Pantalla totalmente negra: revisar el cable de J15 (orden GND, VCC, SCL, SDA, RES, DC, BLK) y que BLK esté conectado.

---

## Paso 2 · Verificar los 12 botones

Al encender, el mando parte en **MODO PRUEBA**: la pantalla muestra los 12 botones en gris.

- Al apretar un botón se pinta **verde brillante**.
- Al soltarlo queda **verde oscuro**: ese botón ya está verificado.
- Arriba aparece el conteo **"OK x/12"**. Con los 12 dice **"TODOS OK 12/12"**.

Apretar cada botón y marcar:

| # | Botón | Conector | GPIO | En pantalla | En `joy.cpl` | ✔ |
|---|---|---|---|---|---|---|
| 1 | Arriba | J3.1 | 5 | UP | flecha del punto de vista | ☐ |
| 2 | Abajo | J3.2 | 6 | DN | flecha del punto de vista | ☐ |
| 3 | Izquierda | J3.3 | 7 | IZ | flecha del punto de vista | ☐ |
| 4 | Derecha | J3.4 | 15 | DE | flecha del punto de vista | ☐ |
| 5 | A | J4.1 | 16 | A | botón 1 | ☐ |
| 6 | B | J4.2 | 11 | B | botón 2 | ☐ |
| 7 | X | J4.3 | 12 | X | botón 3 | ☐ |
| 8 | Y | J4.4 | 13 | Y | botón 4 | ☐ |
| 9 | Bumper L | J5.1 | 4 | L | botón 5 | ☐ |
| 10 | Bumper R | J6.1 | 14 | R | botón 6 | ☐ |
| 11 | Menu | J7.2 | 38 | MENU | botón 7 | ☐ |
| 12 | Start | J7.1 | 39 | START | botón 8 | ☐ |

**Probarlo también en Windows:** escribir `joy.cpl` en el buscador → "Mando PALPER" → Propiedades.

**Si un botón falla:**
- **No se pinta nunca:** revisar la soldadura del conector JST, el cable y que el botón cierre a **GND** (el último pin de cada conector).
- **Está verde todo el tiempo sin tocarlo:** el pin está en corto con GND (soldadura o cable pelado).
- **Se pinta otro botón:** los cables del conector están en otro orden. Comparar con la columna "Conector".

---

## Paso 3 · Luces con el sonido del juego

El mando no tiene micrófono: **el PC escucha el audio del juego** y le avisa al mando por el mismo cable USB.

1. Instalar Python (python.org; marcar "Add to PATH") y, en la terminal:
   ```
   pip install pyaudiowpatch pyserial numpy
   ```
2. En el mando, mantener **START + MENU por 1,5 s** para pasar a **MODO JUEGO** (pantalla negra con "PALPER").
3. **Probar sin audio:** en la carpeta `PC`:
   ```
   python luces_sonido.py --demo
   ```
   La pantalla debe dar 15 destellos de colores.
4. **Con el juego:**
   ```
   python luces_sonido.py
   ```
   Se ve el volumen en vivo y un `*` cada vez que manda un destello.
5. **Ajustes:**
   - Pocos destellos → `--sensibilidad 4` o `--umbral -30`
   - Demasiados destellos → `--sensibilidad 9` o `--umbral -20`

**Prueba rápida sin Python:** abrir el Monitor serie de Arduino (por el USB del mando), escribir `L200` y Enter → un destello.

**Si dice "No encontré el mando":** el cable debe ir al USB que dice "USB". O indicar el puerto: `python luces_sonido.py --port COM7` (el número aparece en el Administrador de dispositivos).

---

## Cómo funciona (para el informe)

- **Firmware:** el ESP32-S3 se presenta al PC como dos cosas por el mismo cable: un **joystick USB** (12 botones) y un **puerto serie**. Lee los botones cada 5 ms y solo envía cuando algo cambia.
- **Pantalla:** ST7789 240×240 por SPI (SCL 17, SDA 18, RES 8, DC 9) con la luz de fondo (BLK, GPIO 10) controlada por PWM.
- **Luces:** el programa del PC mide el volumen del audio cada ~20 ms. Si sube de golpe sobre el promedio de los últimos ~2 s (y pasa un mínimo), manda `L<nivel>`. El mando pinta la pantalla de un color (blanco si es muy fuerte), sube la luz de fondo al máximo y la baja de a poco en 0,25 s.
