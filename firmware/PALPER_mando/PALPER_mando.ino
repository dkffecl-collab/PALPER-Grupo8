/*
  PALPER v1.1 - Firmware del mando (ESP32-S3-DevKitC-1 N16R8)  -  version 2
  ---------------------------------------------------------------------------
  Que hace:
    1. Funciona como JOYSTICK USB (12 botones: cruceta, A B X Y, L R, Start, Menu).
    2. MODO PRUEBA: la pantalla muestra los 12 botones. Cada boton se pinta
       verde brillante mientras esta apretado y queda verde oscuro cuando ya
       se verifico una vez. Arriba aparece el conteo "OK x/12".
    3. MODO JUEGO: pantalla negra con el logo. Cuando el programa del PC
       (luces_sonido.py) detecta un sonido fuerte en el juego, manda un aviso
       por el mismo cable USB y la pantalla lanza un destello de color.
    Para cambiar de modo: mantener START + MENU juntos por 1,5 segundos.

  Pines: ver pines.h (sale de hardware/netlist.csv).

  Bibliotecas (Herramientas > Gestionar bibliotecas):
    - "Adafruit ST7735 and ST7789 Library"  (instala tambien "Adafruit GFX")

  Configuracion en Arduino IDE (Herramientas):
    Placa ............ "ESP32S3 Dev Module"
    USB Mode ......... "USB-OTG (TinyUSB)"
    USB CDC On Boot .. "Enabled"
    Flash Size ....... "16MB"
    PSRAM ............ "OPI PSRAM"
  Subir por el USB que dice "COM". Usar el mando por el USB que dice "USB".

  Aviso que manda el PC por el puerto serie:  "L<nivel>\n"  con nivel 0-255
  (tambien se puede probar escribiendo L200 en el Monitor serie y Enter).
*/

#if ARDUINO_USB_MODE
#error "Cambia Herramientas -> USB Mode a 'USB-OTG (TinyUSB)'."
#endif

#include "USB.h"
#include "USBHIDGamepad.h"
#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ST7789.h>
#include "pines.h"   // todos los pines de la placa estan en pines.h

// Giro de la pantalla: 0 = normal, 2 = girada 180 grados (al reves).
// Si queda de lado, prueba 1 o 3.
const int ROTACION_PANTALLA = 2;

// Si los colores salen invertidos (negro se ve blanco), cambia a true.
const bool INVERTIR_COLORES = false;
// Brillo normal de la luz de fondo (0-255) y brillo del destello.
const int BRILLO_BASE = 140;
const int BRILLO_DESTELLO = 255;

// La pantalla de 7 pines no tiene CS: va -1 y se usa SPI modo 3.
Adafruit_ST7789 tft(&SPI, -1, PIN_LCD_DC, PIN_LCD_RES);

// ----------------------- Botones -----------------------
// Cada boton: pin, numero en el joystick (-1 = va en la cruceta), nombre,
// y donde se dibuja en la pantalla (centro x, y, ancho, alto, si es redondo).
struct Boton {
  int pin;
  int numeroJoystick;
  const char *nombre;
  int x, y, w, h;
  bool redondo;
};

enum { B_UP, B_DOWN, B_LEFT, B_RIGHT, B_A, B_B, B_X, B_Y, B_L, B_R, B_MENU, B_START, N_BOTONES };

Boton botones[N_BOTONES] = {
  // pin (pines.h)  joy  nombre     x    y   w   h  redondo
  { PIN_UP,        -1,  "UP",      60,  95, 30, 28,  false },
  { PIN_DOWN,      -1,  "DN",      60, 155, 30, 28,  false },
  { PIN_LEFT,      -1,  "IZ",      28, 125, 30, 28,  false },
  { PIN_RIGHT,     -1,  "DE",      92, 125, 30, 28,  false },
  { PIN_A,          0,  "A",      212, 125, 30, 30,  true  },
  { PIN_B,          1,  "B",      180, 155, 30, 30,  true  },
  { PIN_X,          2,  "X",      180,  95, 30, 30,  true  },
  { PIN_Y,          3,  "Y",      148, 125, 30, 30,  true  },
  { PIN_BUMPER_L,   4,  "L",       45,  48, 64, 24,  false },
  { PIN_BUMPER_R,   5,  "R",      195,  48, 64, 24,  false },
  { PIN_MENU,       6,  "MENU",    88, 200, 56, 22,  false },
  { PIN_START,      7,  "START",  152, 200, 56, 22,  false },
};

bool apretadoAhora[N_BOTONES];
bool dibujadoApretado[N_BOTONES];
bool verificado[N_BOTONES];
bool dibujadoVerificado[N_BOTONES];

USBHIDGamepad mando;

// Puerto serie por el USB del mando (el que usa luces_sonido.py).
// Se crea siempre, este como este "USB CDC On Boot" en Herramientas.
#if ARDUINO_USB_CDC_ON_BOOT
  #define PUERTO_PC Serial
#else
  USBCDC PuertoUSB(0);
  #define PUERTO_PC PuertoUSB
#endif

// ----------------------- Estado -----------------------
enum Modo { MODO_PRUEBA, MODO_JUEGO };
Modo modo = MODO_PRUEBA;

uint32_t estadoAnterior = 0xFFFFFFFF;
uint8_t cruzetaAnterior = 255;
unsigned long inicioCombo = 0;
bool comboUsado = false;

// Destello
bool enDestello = false;
unsigned long finColorDestello = 0;   // hasta cuando se ve el color
unsigned long finFadeDestello = 0;    // hasta cuando baja la luz de fondo
const unsigned long DURACION_COLOR = 90;
const unsigned long DURACION_FADE = 250;
uint8_t colorIndice = 0;

// Lectura del puerto serie
char lineaSerie[16];
int largoLinea = 0;

// ----------------------- Colores -----------------------
const uint16_t GRIS_OSCURO = 0x2104;
const uint16_t GRIS = 0x7BEF;
const uint16_t VERDE_OSCURO = 0x0320;
const uint16_t COLORES_DESTELLO[] = {ST77XX_CYAN, ST77XX_MAGENTA, ST77XX_YELLOW, ST77XX_ORANGE, ST77XX_BLUE, ST77XX_RED};
const int N_COLORES = sizeof(COLORES_DESTELLO) / sizeof(COLORES_DESTELLO[0]);

// ----------------------- Dibujo -----------------------
void dibujarBoton(int i) {
  Boton &b = botones[i];
  uint16_t relleno, borde, texto;
  if (apretadoAhora[i]) {        // apretado ahora: verde brillante
    relleno = ST77XX_GREEN; borde = ST77XX_WHITE; texto = ST77XX_BLACK;
  } else if (verificado[i]) {    // ya probado: verde oscuro
    relleno = VERDE_OSCURO; borde = ST77XX_GREEN; texto = ST77XX_WHITE;
  } else {                       // nunca apretado: gris
    relleno = GRIS_OSCURO; borde = GRIS; texto = GRIS;
  }
  int x0 = b.x - b.w / 2, y0 = b.y - b.h / 2;
  if (b.redondo) {
    int r = b.w / 2;
    tft.fillCircle(b.x, b.y, r, relleno);
    tft.drawCircle(b.x, b.y, r, borde);
  } else {
    tft.fillRoundRect(x0, y0, b.w, b.h, 5, relleno);
    tft.drawRoundRect(x0, y0, b.w, b.h, 5, borde);
  }
  // Texto centrado (tamano 1 = 6x8 px por letra)
  int largo = strlen(b.nombre) * 6;
  tft.setTextSize(1);
  tft.setTextColor(texto);
  tft.setCursor(b.x - largo / 2, b.y - 4);
  tft.print(b.nombre);
  dibujadoApretado[i] = apretadoAhora[i];
  dibujadoVerificado[i] = verificado[i];
}

int contarVerificados() {
  int n = 0;
  for (int i = 0; i < N_BOTONES; i++) if (verificado[i]) n++;
  return n;
}

void dibujarConteo() {
  int n = contarVerificados();
  tft.fillRect(0, 0, 240, 30, ST77XX_BLACK);
  tft.setTextSize(2);
  tft.setCursor(8, 8);
  if (n == N_BOTONES) {
    tft.setTextColor(ST77XX_GREEN);
    tft.print("TODOS OK 12/12");
  } else {
    tft.setTextColor(ST77XX_WHITE);
    tft.print("PRUEBA  OK ");
    tft.print(n);
    tft.print("/12");
  }
}

void dibujarPantallaPrueba() {
  tft.fillScreen(ST77XX_BLACK);
  dibujarConteo();
  for (int i = 0; i < N_BOTONES; i++) dibujarBoton(i);
  tft.setTextSize(1);
  tft.setTextColor(GRIS);
  tft.setCursor(14, 226);
  tft.print("START+MENU 1,5 s: cambiar de modo");
}

void dibujarPantallaJuego() {
  tft.fillScreen(ST77XX_BLACK);
  tft.setTextColor(ST77XX_WHITE);
  tft.setTextSize(4);
  tft.setCursor(36, 90);
  tft.print("PALPER");
  tft.setTextSize(1);
  tft.setTextColor(GRIS);
  tft.setCursor(66, 135);
  tft.print("modo juego - GRUPO 8");
  tft.setCursor(14, 226);
  tft.print("START+MENU 1,5 s: cambiar de modo");
}

void dibujarPantallaActual() {
  if (modo == MODO_PRUEBA) dibujarPantallaPrueba();
  else dibujarPantallaJuego();
}

// ----------------------- Destello -----------------------
void lanzarDestello(int nivel) {
  if (enDestello) return;                 // uno a la vez
  if (nivel < 0) nivel = 0;
  if (nivel > 255) nivel = 255;
  uint16_t color;
  if (nivel >= 220) {
    color = ST77XX_WHITE;                 // sonido muy fuerte: blanco
  } else {
    color = COLORES_DESTELLO[colorIndice];
    colorIndice = (colorIndice + 1) % N_COLORES;
  }
  tft.fillScreen(color);
  analogWrite(PIN_LCD_BLK, BRILLO_DESTELLO);
  enDestello = true;
  finColorDestello = millis() + DURACION_COLOR;
  finFadeDestello = finColorDestello + DURACION_FADE;
}

void actualizarDestello() {
  if (!enDestello) return;
  unsigned long ahora = millis();
  if (ahora < finColorDestello) return;
  if (ahora < finFadeDestello) {
    // Primera vez despues del color: volver a dibujar la pantalla normal
    static unsigned long ultimoDestello = 0;
    if (ultimoDestello != finColorDestello) {
      ultimoDestello = finColorDestello;
      dibujarPantallaActual();
    }
    // La luz de fondo baja de a poco hasta el brillo normal
    long resto = finFadeDestello - ahora;
    int brillo = BRILLO_BASE + (BRILLO_DESTELLO - BRILLO_BASE) * resto / (long)DURACION_FADE;
    analogWrite(PIN_LCD_BLK, brillo);
    return;
  }
  analogWrite(PIN_LCD_BLK, BRILLO_BASE);
  enDestello = false;
}

// ----------------------- Puerto serie -----------------------
void leerSerie(Stream &puerto) {
  while (puerto.available() > 0) {
    char c = (char)puerto.read();
    if (c == '\n' || c == '\r') {
      lineaSerie[largoLinea] = '\0';
      if (largoLinea > 1 && (lineaSerie[0] == 'L' || lineaSerie[0] == 'l')) {
        lanzarDestello(atoi(lineaSerie + 1));
      }
      largoLinea = 0;
    } else if (largoLinea < (int)sizeof(lineaSerie) - 1) {
      lineaSerie[largoLinea++] = c;
    }
  }
}

// ----------------------- Joystick -----------------------
uint8_t leerCruceta() {
  bool up = apretadoAhora[B_UP], down = apretadoAhora[B_DOWN];
  bool left = apretadoAhora[B_LEFT], right = apretadoAhora[B_RIGHT];
  if (up && down) { up = false; down = false; }
  if (left && right) { left = false; right = false; }
  if (up && right)   return HAT_UP_RIGHT;
  if (up && left)    return HAT_UP_LEFT;
  if (down && right) return HAT_DOWN_RIGHT;
  if (down && left)  return HAT_DOWN_LEFT;
  if (up)            return HAT_UP;
  if (down)          return HAT_DOWN;
  if (left)          return HAT_LEFT;
  if (right)         return HAT_RIGHT;
  return HAT_CENTER;
}

void revisarCambioDeModo() {
  bool combo = apretadoAhora[B_START] && apretadoAhora[B_MENU];
  if (!combo) { inicioCombo = 0; comboUsado = false; return; }
  if (inicioCombo == 0) inicioCombo = millis();
  if (!comboUsado && millis() - inicioCombo > 1500) {
    comboUsado = true;
    modo = (modo == MODO_PRUEBA) ? MODO_JUEGO : MODO_PRUEBA;
    if (!enDestello) dibujarPantallaActual();
    PUERTO_PC.println(modo == MODO_PRUEBA ? "Modo PRUEBA" : "Modo JUEGO");
  }
}

// ----------------------- Setup y loop -----------------------
void setup() {
  for (int i = 0; i < N_BOTONES; i++) {
    pinMode(botones[i].pin, INPUT_PULLUP);
    apretadoAhora[i] = false;
    verificado[i] = false;
  }

  pinMode(PIN_LCD_BLK, OUTPUT);
  analogWrite(PIN_LCD_BLK, BRILLO_BASE);

  Serial.begin(115200);
#if !ARDUINO_USB_CDC_ON_BOOT
  PUERTO_PC.begin(115200);
#endif

  mando.begin();
  USB.productName("Mando PALPER");
  USB.manufacturerName("Grupo 8");
  USB.begin();

  // SPI por hardware en los pines de la placa (SCK 17, MOSI 18, sin MISO, sin CS)
  SPI.begin(PIN_LCD_SCL, -1, PIN_LCD_SDA, -1);
  tft.init(240, 240, SPI_MODE3);
  tft.setSPISpeed(40000000);
  tft.setRotation(ROTACION_PANTALLA);
  tft.invertDisplay(!INVERTIR_COLORES);   // las IPS ST7789 normalmente necesitan inversion activada
  dibujarPantallaActual();

  PUERTO_PC.println("Mando PALPER v2 listo");
}

void loop() {
  // 1. Leer los 12 botones
  for (int i = 0; i < N_BOTONES; i++) {
    apretadoAhora[i] = (digitalRead(botones[i].pin) == LOW);
    if (apretadoAhora[i] && !verificado[i]) {
      verificado[i] = true;
      PUERTO_PC.print("Verificado: ");
      PUERTO_PC.println(botones[i].nombre);
    }
  }

  // 2. Enviar al PC como joystick (solo cuando algo cambia)
  uint32_t estado = 0;
  for (int i = 0; i < N_BOTONES; i++) {
    if (botones[i].numeroJoystick >= 0 && apretadoAhora[i]) estado |= (1UL << botones[i].numeroJoystick);
  }
  uint8_t hat = leerCruceta();
  if (estado != estadoAnterior || hat != cruzetaAnterior) {
    mando.send(0, 0, 0, 0, 0, 0, hat, estado);
    estadoAnterior = estado;
    cruzetaAnterior = hat;
  }

  // 3. Cambio de modo con START + MENU
  revisarCambioDeModo();

  // 4. Avisos de sonido desde el PC
  leerSerie(PUERTO_PC);
#if !ARDUINO_USB_CDC_ON_BOOT
  leerSerie(Serial);   // tambien acepta avisos por el USB "COM"
#endif
  actualizarDestello();

  // 5. Actualizar la pantalla de prueba (solo los botones que cambiaron)
  if (modo == MODO_PRUEBA && !enDestello) {
    bool cambioConteo = false;
    for (int i = 0; i < N_BOTONES; i++) {
      if (apretadoAhora[i] != dibujadoApretado[i] || verificado[i] != dibujadoVerificado[i]) {
        if (verificado[i] != dibujadoVerificado[i]) cambioConteo = true;
        dibujarBoton(i);
      }
    }
    if (cambioConteo) dibujarConteo();
  }

  delay(5);
}
