# DECISIONES.md — PALPER v1.1 (rediseño de la v1.0)

Fecha: 2026-10-19. Rediseño completo de la v1.0 (hecha con Gemini). Fuente de los datos: `scripts/palper_diseno.py`.

## Decisiones confirmadas por el alumno

| ID | Decisión | Motivo |
|---|---|---|
| D-01 | Se diseña la versión descrita en el PDF de la v1.0 (`datasheets/descripcion_v1_gemini.pdf`): 5 conectores JST-XH agrupados (J3 cruceta, J4 acción, J5/J6 bumpers, J7 start/menu) y pantalla IPS SPI de 7 pines (J15). | `ESPECIFICACION.md` describe otra placa (12 conectores 1x02 y LCD I2C de 4 pines). El alumno eligió la versión del PDF. **La especificación debe actualizarse** para que coincida (solo el alumno puede editarla). |
| D-03 | La pantalla se alimenta a 3.3 V desde J1.1/J1.2 (pin 3V3 del módulo). | Pantallas IPS ST7789 de 7 pines trabajan a 3.3 V. |

## Supuestos (revisar)

| ID | Supuesto | Por qué | Qué pasa si está mal |
|---|---|---|---|
| D-02 | Pinout del ESP32-S3-DevKitC-1 N16R8 "Dual Type-C" estándar: J1 = 3V3, 3V3, RST, IO4, IO5, IO6, IO7, IO15, IO16, IO17, IO18, IO8, IO3, IO46, IO9, IO10, IO11, IO12, IO13, IO14, 5V, GND. J2 = GND, TX, RX, IO1, IO2, IO42, IO41, IO40, IO39, IO38, IO37, IO36, IO35, IO0, IO45, IO48, IO47, IO21, IO20, IO19, GND, GND. | La foto `esp32_pinout.jpeg` que menciona la especificación **no venía en el ZIP**. Este pinout coincide con los GPIO que pide la sección 2 y con los pines que usó la v1.0. | Si la serigrafía del módulo real es distinta, hay que reasignar redes en `palper_diseno.py` y regenerar. **Verificar con el módulo en mano antes de fabricar.** |
| D-04 | El módulo va en la cara inferior con los componentes hacia abajo, la antena hacia x = 0 (pin 1 en x = 23) y el USB hacia x = 99. J1 (lado 3V3) es la fila superior (y = 9.75). | Coincide con la sección 6 y con la v1.0. | Si se inserta girado 180°, 3V3 y GND quedan cambiados. La serigrafía B.SilkS marca pin 1, antena y USB. |
| D-05 | J15 tiene el pin 1 (GND) a la izquierda (x = 41.88) y el centro de la fila en x = 49.5. | Con la pantalla montada sobre la placa y mirando al usuario, el orden típico del módulo es GND, VCC, SCL, SDA, RES, DC, BLK de izquierda a derecha. En la v1.0 el pin 1 estaba a la derecha y la fila no estaba centrada. | Si el módulo de pantalla tiene otro orden de pines o va colgando hacia afuera, hay que invertir J15. |
| D-06 | Separación entre filas del módulo: 24.5 mm (sección 2). | Dato de la especificación. | Medir con calibre antes de fabricar. |

## Cambios respecto de la v1.0 (y por qué)

| ID | Cambio | Motivo |
|---|---|---|
| C-01 | **J2.2 ya no está conectado a GND.** | En la v1.0, J2.2 iba a GND, pero en este módulo ese pin es TX (GPIO43): la salida serie quedaba en cortocircuito con masa. |
| C-02 | Esquemático real con símbolos oficiales de KiCad 9 (ERC 0) y DRC con paridad 0. | En la v1.0, el `.kicad_sch` estaba vacío: el verificador decía "sin errores" porque no tenía nada con qué comparar. |
| C-03 | Reasignación de GPIO (permitida por las secciones 5 y 8) para que **todas las señales vayan en F.Cu, sin cruces ni vías**. | La v1.0 tenía 898 mm de pista, 9 vías y 7 redes pasando por B.Cu (cortaban el plano). La v1.1 tiene 421 mm, 0 vías y nada en B.Cu. |
| C-04 | Pantalla: SCL = IO17 (J1.10), SDA = IO18 (J1.11), RES = IO8 (J1.12), DC = IO9 (J1.15), BLK = IO10 (J1.16). | Son los pines justo debajo de J15. La v1.0 sacaba RES/DC/BLK de J2 (la otra fila), lo que obligaba a cruzar la placa. El SPI del ESP32-S3 puede ir en cualquier GPIO (matriz GPIO). |
| C-05 | Botones: UP = IO5, DOWN = IO6, LEFT = IO7, RIGHT = IO15, A = IO16, B = IO11, X = IO12, Y = IO13, BUMPER_L = IO4, BUMPER_R = IO14, START = IO39, MENU = IO38. | Abanico ordenado sin cruces. Se evitan strapping (IO0, IO3, IO45, IO46), TX/RX, USB nativo (IO19/IO20), PSRAM octal del N16R8 (IO35–IO37) y el LED RGB (IO48). |
| C-06 | Plano GND en **B.Cu** (la v1.0 lo tenía en F.Cu). Un único polígono continuo. Todos los GND son THT y se conectan al plano por alivio térmico. | Sección 8 de la especificación. |
| C-07 | Contorno exacto de 99 × 44 mm con esquinas r = 2.5 mm (la v1.0 medía 98.6 × 43.1 y no tenía esquinas redondeadas). Agujeros M3 en (3.5, 3.5), (95.5, 3.5), (3.5, 40.5) y (95.5, 40.5) (la v1.0 los tenía 0.5 mm corridos). | Sección 6. |
| C-08 | +3V3 en pista de 0.40 mm (net class `Potencia`) y señales en 0.25 mm (la v1.0 usaba 0.20 mm para todo). | Sección 8. |
| C-09 | Todas las huellas bloqueadas (`locked`). | Sección 6 / AGENTS.md. |
| C-10 | Reglas DFM completas en `.kicad_pro`: anillo de vía 0.15 mm, cobre a borde 0.30 mm, margen de agujero 0.25 mm y texto 1.0 / 0.15 mm. | La v1.0 tenía el anillo de vía en 0.10 mm y el texto mínimo en 0.8 / 0.08 mm. |
| C-11 | Serigrafía: nombre de cada pin de la pantalla, leyenda de pines de J3/J4/J7, nombres de J5/J6, "PALPER v1.0" y, en B.SilkS, pin 1, antena y sentido del USB del módulo. | Sección 9. |
| C-12 | Archivos en formato **KiCad 9** (abren en KiCad 9 y 10). | La sección 10 pide que abra en KiCad 9.0. |

## Colocación final (mm, origen arriba a la izquierda de la placa)

| Ref | Pin 1 en | Orientación | Cara |
|---|---|---|---|
| J1 | (23.00, 9.75) | fila hacia +x | Bottom |
| J2 | (23.00, 34.25) | fila hacia +x | Bottom |
| J15 | (41.88, 5.00) | fila hacia +x, centro en x = 49.5 | Top |
| J3 | (10.0, 17.0) | pines hacia abajo, cable sale a la izquierda | Top |
| J4 | (89.0, 27.0) | pines hacia arriba, cable sale a la derecha | Top |
| J5 | (15.0, 10.0) | cable sale hacia arriba | Top |
| J6 | (86.5, 10.0) | cable sale hacia arriba | Top |
| J7 | (45.75, 39.0) | vertical, centro en x = 49.5 | Top |

En KiCad la placa está desplazada (+50, +50) mm en la hoja. El origen de rejilla y el auxiliar están en la esquina superior izquierda de la placa.

## Nota sobre la verificación

`scripts/verificar.py` usa opciones de kicad-cli 10 (`--refill-zones`, `--save-board`, `pcb export stats`) que no existen en la 9. Si se ejecuta con KiCad 10 sobre los archivos del proyecto, los guarda en formato 10 y dejan de abrir en KiCad 9. Por eso:
- el resultado oficial se obtuvo con KiCad 10 sobre una **copia** (`verificacion/verificar_salida.txt`);
- sobre los archivos reales se corrió el DRC y el ERC de KiCad 9 (`verificacion/drc_k9.json`, `verificacion/erc_k9.json`): 0 violaciones.
