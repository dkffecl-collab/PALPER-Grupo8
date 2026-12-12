# ESPECIFICACION.md — Especificación de la PCB

Nombre del proyecto (sin espacios ni tildes, se usará como nombre de archivo): `PALPER_PCB`

Autor: `GRUPO 8`   Fecha: `29-10-2026`   Versión de la especificación: `1.1`

---

## 0. Entorno

| Dato | Valor |
| :--- | :--- |
| Sistema operativo | `Windows 11` |
| Versión de KiCad y ruta de `kicad-cli` | `9.0 — C:\Program Files\KiCad\9.0\bin\kicad-cli.exe` |
| Agente y modelo | `Gemini` |
| Fabricante y servicio | `JLCPCB, PCB de 2 capas, sin ensamblaje` |
| Fuentes autorizadas para descargar huellas que no estén en KiCad | `ninguna` |

## 1. Objetivo del circuito

Mando de juego modular tipo SNES que se conecta por USB a un PC. Un microcontrolador ESP32 procesa las entradas y controla una pantalla IPS SPI de 240x240 (7 pines). Los botones y la pantalla no van soldados directamente a la placa principal; la PCB utiliza conectores JST XH y headers hembra donde se enchufarán los periféricos externos, permitiendo modularidad mecánica. La placa solo lleva el ESP32, los conectores y agujeros de montaje; no hay alimentación externa (se alimenta por el USB del módulo).

    [USB-C del PC] --> [ESP32] --> [Conectores JST XH] --> Cables externos --> [Botones / Bumpers]
                             \---> [Conector 1x07] ------> Cables externos --> [Pantalla IPS SPI]

## 2. Microcontrolador o módulo principal

Módulo ESP32-S3-N16R8 Dual Type-C Development Board con pines presoldados, montado sobre dos sockets hembra 1x22 de paso 2.54 mm. 
Distancia nominal entre las dos filas de pines: 24.5 mm (sujeto a validación física con pie de metro).
Pinout basado en D-02 (verificable físicamente).
El módulo integra reguladores y puerto USB; la placa principal no lleva alimentación propia. 
Huella: usar `Connector_PinSocket_2.54mm:PinSocket_1x22_P2.54mm_Vertical` x2.

## 3. Alimentación

Toda la energía viene del PC a través del conector USB-C integrado en el módulo ESP32. 
La placa principal no lleva regulador de voltaje. Se extraen 3.3V y GND directamente de los pines del módulo ESP32 para alimentar la pantalla lógica y proveer retorno a tierra a los botones.

## 4. Lista de componentes (BOM)

| Ref | Cant | Descripción | Encapsulado | Montaje | Cara | Librería:Huella | MPN (JLCPCB/LCSC) |
|---|---|---|---|---|---|---|---|
| J1, J2 | 2 | Socket hembra 1x22, 2.54 mm para ESP32 | THT | THT | Bottom | `Connector_PinSocket_2.54mm:PinSocket_1x22_P2.54mm_Vertical` | Genérico (Pin Header 2.54mm) |
| J15 | 1 | Socket hembra 1x07, 2.54 mm para Pantalla IPS | THT | THT | Top | `Connector_PinSocket_2.54mm:PinSocket_1x07_P2.54mm_Vertical` | Genérico |
| J3, J4 | 2 | Conector JST XH 5 pines (Cruceta / Acción) | THT | THT | Top | `Connector_JST:JST_XH_S5B-XH-A_1x05_P2.50mm_Horizontal` | S5B-XH-A |
| J5, J6 | 2 | Conector JST XH 2 pines (Bumpers L / R) | THT | THT | Top | `Connector_JST:JST_XH_S2B-XH-A_1x02_P2.50mm_Horizontal` | S2B-XH-A |
| J7 | 1 | Conector JST XH 4 pines (Start / Menu) | THT | THT | Top | `Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical` | B4B-XH-A |
| H1-H4 | 4 | Agujero de montaje M3 | NPTH 3.2 | - | - | `MountingHole:MountingHole_3.2mm_M3` | - |

## 5. Conexiones (netlist funcional)

| Red/Señal | Origen (Periféricos) | Destino (ESP32) | Notas |
|---|---|---|---|
| BOTON_UP, DOWN, LEFT, RIGHT | J3 (Cruceta) | J1.5, J1.6, J1.7, J1.8 | - |
| BOTON_A, B, X, Y | J4 (Acción) | J1.9, J1.17, J1.18, J1.19 | - |
| BUMPER_L, BUMPER_R | J5, J6 | J1.4, J1.20 | - |
| BOTON_START, MENU | J7 | J2.9, J2.10 | - |
| LCD_SCL, SDA, RES, DC, BLK | J15.3 a J15.7 | J1.10, J1.11, J1.12, J1.15, J1.16 | Bus SPI Pantalla IPS. |
| +3V3 | J15.2 | J1.1 y J1.2 | Alimentación LCD. (Puente manual para DFM). |
| GND | Último pin de todos los JST y J15.1 | J2.1, J2.21, J2.22, J1.22 | Plano de masa unificado en B.Cu. |

## 6. Mecánica y posiciones

Contorno de la placa: 99 x 44 mm, rectángulo con esquinas redondeadas r = 2.5 mm. Origen (0,0) arriba a la izquierda.
Agujeros de montaje (H1-H4): M3 NPTH 3.2 mm ubicados en (3.5, 3.5), (95.5, 3.5), (3.5, 40.5) y (95.5, 40.5).

Componentes en cara Top (THT):
- J15 (Pantalla LCD 7P): x = 41.88, y = 5.0 (orientación horizontal).
- J3 (Cruceta 5P): x = 10.0, y = 17.0 (horizontal, salida izquierda).
- J4 (Acción 5P): x = 89.0, y = 27.0 (horizontal, salida derecha).
- J5 (Bumper L 2P): x = 15.0, y = 10.0 (salida arriba).
- J6 (Bumper R 2P): x = 86.5, y = 10.0 (salida arriba).
- J7 (Start/Menu 4P): x = 45.75, y = 39.0 (vertical).

Componentes en cara Bottom (ESP32):
- J1 y J2 (Sockets del ESP32): Dispuestos horizontalmente. J1 en y = 9.75, J2 en y = 34.25. Pin 1 en x = 23.0.

## 7. Fabricante y reglas de diseño (DFM)

| Parámetro | Valor a utilizar |
| :--- | :--- |
| Número de capas | 2 |
| Ancho mínimo de pista (señal) | 0.25 mm |
| Ancho de pistas de potencia | 0.40 mm |
| Separación mínima cobre-cobre (Clearance) | 0.20 mm |
| Vía: diámetro / taladro | 0.60 / 0.30 mm |
| Cobre a borde de placa | 0.30 mm |
| Agujero a agujero | 0.25 mm |
| Serigrafía: trazo / alto de texto | 0.15 / 1.0 mm |
| Alivios térmicos del plano GND | Spoke Width 0.25 mm, Gap 0.25 mm |

## 8. Estrategia de ruteo

- Capa de señales preferente: F.Cu (Cara superior). Todos los quiebres a 45° o 90°.
- Diseño generado con 0 (cero) vías.
- Plano de masa: B.Cu continuo (Cara inferior) generado mediante polígono rellenado conectado por alivios térmicos. 
- *Nota sobre B.Cu:* La cara inferior (B.Cu) está dedicada principalmente al plano GND y no está vacía.

## 9. Serigrafía y marcas

- Texto principal: "PALPER v1.1" y "GRUPO 8 - rev B" en F.SilkS.
- Etiquetar funcionalmente los conectores JST (ej. "1:UP 2:DN 3:IZQ 4:DER 5:GND").
- Etiquetar los 7 pines de J15 (GND, VCC, SCL, SDA, RES, DC, BLK).
- Marcar la posición del PIN 1 y del USB del módulo ESP32 en B.SilkS (espejado para lectura directa al voltear la placa).

## 10. Entregables que espero del agente

- [ ] Proyecto KiCad completo (`.kicad_pro`, `.kicad_sch`, `.kicad_pcb`) que abre sin errores en KiCad `9.0`[cite: 9].
- [ ] ERC y DRC con 0 errores, con los mínimos DFM de la sección 7 escritos en el proyecto[cite: 9].
- [ ] `BOM.csv`, `netlist.csv`, `DECISIONES.md`, `README.md` del proyecto[cite: 9].
- [ ] Imágenes de verificación (`verificacion/`)[cite: 9].
- [ ] Paquete de fabricación (`fabricacion/*.zip`) **solo cuando yo lo apruebe**[cite: 9].

## 11. Decisiones ya tomadas y preguntas abiertas

Decisiones que ya tomaste y no quieres que el agente discuta:
- Los botones físicos NO van soldados en la placa; el agente solo debe colocar los conectores JST XH para enchufar cables.
- La alimentación es exclusiva por USB del módulo; no agregar conectores de energía externos[cite: 9].
- La pantalla a usar es una IPS SPI de 7 pines.

Dudas resueltas en esta revisión:
- El ruteo sin vías y los clearances fueron logrados en 99x44mm ajustando los anchos DFM. Queda pendiente verificar con pie de metro la separación de 24.5mm del ESP32.

## 12. Restricciones adicionales para el agente

- No usar componentes SMD (montaje superficial); todo debe ser THT (agujero pasante) para facilitar la soldadura a mano[cite: 9].
- No alterar las posiciones fijas bloqueadas de la sección 6 sin autorización expresa[cite: 9].
- No descargar archivos de internet; usar únicamente las librerías oficiales de KiCad y los datos proporcionados[cite: 9].