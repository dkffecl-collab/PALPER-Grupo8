/*
  pines.h - Asignacion de pines del mando PALPER v1.1 (Grupo 8)
  ---------------------------------------------------------------
  Fuente: hardware/netlist.csv (placa PALPER v1.1).
  Modulo: ESP32-S3-DevKitC-1 N16R8. Todos los botones cierran a GND
  y se leen con INPUT_PULLUP (suelto = HIGH, apretado = LOW).

  Si se cambia un pin en la PCB, se cambia SOLO aqui.
*/
#pragma once

// ---------------- Botones ----------------
//                  GPIO     Conector  Pin modulo
const int PIN_UP       = 5;   // J3.1     J1.5
const int PIN_DOWN     = 6;   // J3.2     J1.6
const int PIN_LEFT     = 7;   // J3.3     J1.7
const int PIN_RIGHT    = 15;  // J3.4     J1.8
const int PIN_A        = 16;  // J4.1     J1.9
const int PIN_B        = 11;  // J4.2     J1.17
const int PIN_X        = 12;  // J4.3     J1.18
const int PIN_Y        = 13;  // J4.4     J1.19
const int PIN_BUMPER_L = 4;   // J5.1     J1.4
const int PIN_BUMPER_R = 14;  // J6.1     J1.20
const int PIN_MENU     = 38;  // J7.2     J2.10
const int PIN_START    = 39;  // J7.1     J2.9

// ---------------- Pantalla ST7789 240x240 (J15, 7 pines, sin CS) ----------------
const int PIN_LCD_SCL = 17;   // J15.3    J1.10  (reloj SPI)
const int PIN_LCD_SDA = 18;   // J15.4    J1.11  (datos SPI, MOSI)
const int PIN_LCD_RES = 8;    // J15.5    J1.12  (reset)
const int PIN_LCD_DC  = 9;    // J15.6    J1.15  (dato/comando)
const int PIN_LCD_BLK = 10;   // J15.7    J1.16  (luz de fondo, PWM)
// J15.1 = GND, J15.2 = 3V3 (pines 3V3 del modulo)
