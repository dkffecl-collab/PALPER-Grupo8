# /cad — Carcasa y piezas

![Piezas impresas](render/piezas_stl.png)

| Carpeta / archivo | Qué va | Estado |
|---|---|---|
| [`step_piezas/`](step_piezas) | **Versión final** de cada pieza en STEP (exportada desde Fusion 360, 04-12-2026) | ✅ |
| [`stl/`](stl) | **Un STL por pieza**, generado desde los STEP finales (listo para el laminador) | ✅ |
| [`pcb/PCB_PALPER.step`](pcb/PCB_PALPER.step) | Modelo 3D de la placa exportado desde KiCad (para ensamblar en Fusion) | ✅ |
| [`render/`](render) | Vista de las 11 piezas (`piezas_stl.png`) + renders del equipo | ✅ / *agregar render final* |
| [`fusion360/`](fusion360) | Archivo de Fusion 360 (`.f3d`/`.f3z`) con el **STEP de la PCB** dentro de la carcasa | *PENDIENTE* |
| [`probeta/`](probeta) | Probeta de holguras: STL, fotos y [`PROBETA_Y_HOLGURAS.md`](probeta/PROBETA_Y_HOLGURAS.md) | *PENDIENTE* |
| [`FICHA_CMF.md`](FICHA_CMF.md) | Color, material y acabado de cada pieza | Parcial |

## Lista de piezas

Nombre de archivo: `SD_BL_108_<pieza>_<cantidad>_<color>`. Medidas sacadas de los STEP (caja que encierra la pieza).

| Pieza | Archivo (STEP / STL) | Cant. | Color | Medidas (mm) | Volumen (cm³) | Qué es |
|---|---|---|---|---|---|---|
| 1 | `SD_BL_108_1_1_BLANCO` | 1 | Blanco | 202 × 124 × 50 | 340,7 | Carcasa principal (cuerpo con empuñaduras) |
| 2 | `SD_BL_108_2_1_NEGRO` | 1 | Negro | 172 × 85 × 20 | 49,8 | Tapa frontal con las 2 aberturas para los módulos |
| 3 | `SD_BL_108_3_1_NEGRO` | 1 | Negro | 52 × 42 × 13 | 5,7 | Jaula del módulo (lado cruceta) |
| 4 | `SD_BL_108_4_1_NEGRO` | 1 | Negro | 52 × 42 × 13 | 5,7 | Jaula del módulo (lado botones) |
| 5 | `SD_BL_108_5_1_BLANCO` (.stp) | 1 | Blanco | 40 × 40 × 6 | 2,9 | Tapa de la jaula de la cruceta (`TAPA_JAULA_CRUZETA_V3`) |
| 6 | `SD_BL_108_6_1_BLANCO` | 1 | Blanco | 40 × 40 × 6 | 4,5 | Tapa de la jaula de los botones (4 agujeros) |
| 7 | `SD_BL_108_7_2_NEGRO` | 2 | Negro | 28 × 28 × 11 | 3,5 | Cruceta |
| 8 | `SD_BL_108_8_8_NEGRO` | 8 | Negro | 13 × 13 × 9 | 0,7 | Botón redondo (`Botones_VF`) |
| 9 | `SD_BL_108_9_2_BLANCO` | 2 | Blanco | 11 × 11 × 10 | 0,4 | Botón triangular |
| 10 | `SD_BL_108_10_2_BLANCO` | 2 | Blanco | 11 × 11 × 10 | 0,5 | Botón cuadrado |
| 11 | `SD_BL_108_11_4_NEGRO` | 4 | Negro | 43 × 39 × 15 | 6,7 | Bumper / gatillo |

*La columna "Qué es" se dedujo de la forma de cada pieza: el equipo debe confirmarla.*

**Cómo usar el STEP de la PCB en Fusion 360:** Insertar → Insertar derivado / Cargar → `pcb/PCB_PALPER.step`. La placa mide 99 × 44 mm, con agujeros M3 en (3,5; 3,5), (95,5; 3,5), (3,5; 40,5) y (95,5; 40,5) mm.
