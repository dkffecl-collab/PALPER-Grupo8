"""Datos del diseño PALPER v1.1 (fuente única para el esquemático y el PCB).

No se ejecuta solo: lo importan gen_esquematico.py y gen_pcb.py.
Coordenadas del PCB en mm, origen (0,0) en la esquina superior izquierda de la placa
(sección 6 de ESPECIFICACION.md). Los scripts suman OFFSET al escribir en KiCad.

Pinout asumido: ESP32-S3-DevKitC-1 N16R8 "Dual Type-C" (ver DECISIONES.md, D-02).
  J1 = fila del lado 3V3 (y = 9.75), J2 = fila del lado GND/TX (y = 34.25).
  Pin 1 de ambas filas en x = 23.0 (extremo de la antena); USB hacia x = 99.
"""

# Desplazamiento de la placa dentro de la hoja de KiCad (no afecta a nada físico).
OFFSET = (50.0, 50.0)

PLACA = {"ancho": 99.0, "alto": 44.0, "radio": 2.5}

# Serigrafía física de cada pin del módulo (solo documentación en el esquemático).
GPIO_J1 = {1: "3V3", 2: "3V3", 3: "RST", 4: "IO4", 5: "IO5", 6: "IO6", 7: "IO7", 8: "IO15",
           9: "IO16", 10: "IO17", 11: "IO18", 12: "IO8", 13: "IO3 (strap)", 14: "IO46 (strap)",
           15: "IO9", 16: "IO10", 17: "IO11", 18: "IO12", 19: "IO13", 20: "IO14", 21: "5V", 22: "GND"}
GPIO_J2 = {1: "GND", 2: "TX (IO43)", 3: "RX (IO44)", 4: "IO1", 5: "IO2", 6: "IO42", 7: "IO41",
           8: "IO40", 9: "IO39", 10: "IO38", 11: "IO37 (PSRAM)", 12: "IO36 (PSRAM)",
           13: "IO35 (PSRAM)", 14: "IO0 (strap)", 15: "IO45 (strap)", 16: "IO48 (LED RGB)",
           17: "IO47", 18: "IO21", 19: "IO20 (USB D+)", 20: "IO19 (USB D-)", 21: "GND", 22: "GND"}

# Red de cada pin. Lo que no aparece queda sin conectar (no_connect en el esquemático).
REDES = {
    "J1": {1: "+3V3", 2: "+3V3", 4: "BUMPER_L", 5: "BOTON_UP", 6: "BOTON_DOWN", 7: "BOTON_LEFT",
           8: "BOTON_RIGHT", 9: "BOTON_A", 10: "LCD_SCL", 11: "LCD_SDA", 12: "LCD_RES",
           15: "LCD_DC", 16: "LCD_BLK", 17: "BOTON_B", 18: "BOTON_X", 19: "BOTON_Y",
           20: "BUMPER_R", 22: "GND"},
    "J2": {1: "GND", 9: "BOTON_START", 10: "BOTON_MENU", 21: "GND", 22: "GND"},
    "J15": {1: "GND", 2: "+3V3", 3: "LCD_SCL", 4: "LCD_SDA", 5: "LCD_RES", 6: "LCD_DC", 7: "LCD_BLK"},
    "J3": {1: "BOTON_UP", 2: "BOTON_DOWN", 3: "BOTON_LEFT", 4: "BOTON_RIGHT", 5: "GND"},
    "J4": {1: "BOTON_A", 2: "BOTON_B", 3: "BOTON_X", 4: "BOTON_Y", 5: "GND"},
    "J5": {1: "BUMPER_L", 2: "GND"},
    "J6": {1: "BUMPER_R", 2: "GND"},
    "J7": {1: "BOTON_START", 2: "BOTON_MENU", 4: "GND"},
}

# Función de cada pin de los conectores externos (texto junto al símbolo).
FUNCION = {
    "J15": {1: "GND", 2: "VCC 3V3", 3: "SCL", 4: "SDA", 5: "RES", 6: "DC", 7: "BLK"},
    "J3": {1: "Arriba", 2: "Abajo", 3: "Izquierda", 4: "Derecha", 5: "GND"},
    "J4": {1: "A", 2: "B", 3: "X", 4: "Y", 5: "GND"},
    "J5": {1: "Bumper L", 2: "GND"},
    "J6": {1: "Bumper R", 2: "GND"},
    "J7": {1: "Start", 2: "Menu", 3: "(libre)", 4: "GND"},
}

# Componentes: ref -> (librería símbolo, valor, librería huella, huella)
COMPONENTES = {
    "J1": ("Connector_Generic:Conn_01x22", "ESP32_S3_J1_3V3", "Connector_PinSocket_2.54mm", "PinSocket_1x22_P2.54mm_Vertical"),
    "J2": ("Connector_Generic:Conn_01x22", "ESP32_S3_J2_GND", "Connector_PinSocket_2.54mm", "PinSocket_1x22_P2.54mm_Vertical"),
    "J15": ("Connector_Generic:Conn_01x07", "LCD_IPS_SPI_7P", "Connector_PinSocket_2.54mm", "PinSocket_1x07_P2.54mm_Vertical"),
    "J3": ("Connector_Generic:Conn_01x05", "CRUCETA_5P", "Connector_JST", "JST_XH_S5B-XH-A_1x05_P2.50mm_Horizontal"),
    "J4": ("Connector_Generic:Conn_01x05", "ACCION_5P", "Connector_JST", "JST_XH_S5B-XH-A_1x05_P2.50mm_Horizontal"),
    "J5": ("Connector_Generic:Conn_01x02", "BUMPER_L_2P", "Connector_JST", "JST_XH_S2B-XH-A_1x02_P2.50mm_Horizontal"),
    "J6": ("Connector_Generic:Conn_01x02", "BUMPER_R_2P", "Connector_JST", "JST_XH_S2B-XH-A_1x02_P2.50mm_Horizontal"),
    "J7": ("Connector_Generic:Conn_01x04", "START_MENU_4P", "Connector_JST", "JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical"),
    "H1": ("Mechanical:MountingHole", "M3", "MountingHole", "MountingHole_3.2mm_M3"),
    "H2": ("Mechanical:MountingHole", "M3", "MountingHole", "MountingHole_3.2mm_M3"),
    "H3": ("Mechanical:MountingHole", "M3", "MountingHole", "MountingHole_3.2mm_M3"),
    "H4": ("Mechanical:MountingHole", "M3", "MountingHole", "MountingHole_3.2mm_M3"),
}

# Colocación: ref -> (x_pin1, y_pin1, dirección de la fila de pines, cara, bloqueada)
# "dirección" = vector unitario del pin 1 al pin 2. Para los agujeros: centro.
COLOCACION = {
    "J1": (23.0, 9.75, (1, 0), "B", True),
    "J2": (23.0, 34.25, (1, 0), "B", True),
    "J15": (41.88, 5.0, (1, 0), "F", True),   # centro de la fila en x = 49.5
    "J3": (10.0, 17.0, (0, 1), "F", True),    # salida del cable hacia la izquierda
    "J4": (89.0, 27.0, (0, -1), "F", True),   # salida del cable hacia la derecha
    "J5": (15.0, 10.0, (-1, 0), "F", True),   # salida del cable hacia arriba
    "J6": (86.5, 10.0, (-1, 0), "F", True),
    "J7": (45.75, 39.0, (1, 0), "F", True),   # centro en x = 49.5
    "H1": (3.5, 3.5, None, "F", True),
    "H2": (95.5, 3.5, None, "F", True),
    "H3": (3.5, 40.5, None, "F", True),
    "H4": (95.5, 40.5, None, "F", True),
}

# Rotación de cada huella (grados KiCad) para obtener la dirección anterior.
ROTACION = {"J1": 270, "J2": 270, "J15": 90, "J3": 270, "J4": 90, "J5": 180, "J6": 180, "J7": 0}

ANCHO_SENAL = 0.25
ANCHO_POTENCIA = 0.40

# Pistas en F.Cu: (red, ancho, [puntos]). Todos los quiebres a 45° o 90°. Sin vías.
PISTAS = [
    # Alimentación de la pantalla: J1.1/J1.2 (3V3) -> J15.2
    ("+3V3", ANCHO_POTENCIA, [(23.0, 9.75), (25.54, 9.75)]),
    ("+3V3", ANCHO_POTENCIA, [(25.54, 9.75), (25.54, 7.75), (26.54, 6.75), (43.42, 6.75), (44.42, 5.75), (44.42, 5.0)]),
    # Pantalla SPI: casi vertical desde J15 hacia la fila J1
    ("LCD_SCL", ANCHO_SENAL, [(46.96, 5.0), (46.96, 7.0), (45.86, 8.1), (45.86, 9.75)]),
    ("LCD_SDA", ANCHO_SENAL, [(49.50, 5.0), (49.50, 7.0), (48.40, 8.1), (48.40, 9.75)]),
    ("LCD_RES", ANCHO_SENAL, [(52.04, 5.0), (52.04, 7.0), (50.94, 8.1), (50.94, 9.75)]),
    ("LCD_DC", ANCHO_SENAL, [(54.58, 5.0), (54.58, 6.0), (55.58, 7.0), (57.46, 7.0), (58.56, 8.1), (58.56, 9.75)]),
    ("LCD_BLK", ANCHO_SENAL, [(57.12, 5.0), (60.10, 5.0), (61.10, 6.0), (61.10, 9.75)]),
    # Lado izquierdo: abanico escalonado desde J1.4..J1.8 hacia J5 y J3
    ("BUMPER_L", ANCHO_SENAL, [(30.62, 9.75), (30.62, 11.2), (29.62, 12.2), (16.0, 12.2), (15.0, 11.2), (15.0, 10.0)]),
    ("BOTON_UP", ANCHO_SENAL, [(33.16, 9.75), (33.16, 16.0), (32.16, 17.0), (10.0, 17.0)]),
    ("BOTON_DOWN", ANCHO_SENAL, [(35.70, 9.75), (35.70, 18.5), (34.70, 19.5), (10.0, 19.5)]),
    ("BOTON_LEFT", ANCHO_SENAL, [(38.24, 9.75), (38.24, 21.0), (37.24, 22.0), (10.0, 22.0)]),
    ("BOTON_RIGHT", ANCHO_SENAL, [(40.78, 9.75), (40.78, 23.5), (39.78, 24.5), (10.0, 24.5)]),
    # Lado derecho: abanico escalonado desde J1.9, J1.17..J1.20 hacia J4 y J6
    ("BUMPER_R", ANCHO_SENAL, [(71.26, 9.75), (71.26, 11.2), (72.26, 12.2), (85.5, 12.2), (86.5, 11.2), (86.5, 10.0)]),
    ("BOTON_Y", ANCHO_SENAL, [(68.72, 9.75), (68.72, 18.5), (69.72, 19.5), (89.0, 19.5)]),
    ("BOTON_X", ANCHO_SENAL, [(66.18, 9.75), (66.18, 21.0), (67.18, 22.0), (89.0, 22.0)]),
    ("BOTON_B", ANCHO_SENAL, [(63.64, 9.75), (63.64, 23.5), (64.64, 24.5), (89.0, 24.5)]),
    ("BOTON_A", ANCHO_SENAL, [(43.32, 9.75), (43.32, 26.0), (44.32, 27.0), (89.0, 27.0)]),
    # Abajo: J2.9 / J2.10 -> J7 (Start / Menu)
    ("BOTON_START", ANCHO_SENAL, [(43.32, 34.25), (45.75, 36.68), (45.75, 39.0)]),
    ("BOTON_MENU", ANCHO_SENAL, [(45.86, 34.25), (48.25, 36.64), (48.25, 39.0)]),
]