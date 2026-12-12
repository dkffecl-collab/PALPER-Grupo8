# /cad — Carcasa y piezas

![Diseños en Fusion 360](render/vistas_fusion360.png)

| Carpeta / archivo | Qué va | Estado |
|---|---|---|
| [`step_piezas/`](step_piezas) | **Versión final** de cada pieza en STEP (exportada desde Fusion 360, 04-12-2026) | ✅ |
| [`stl/`](stl) | **Un STL por pieza**, generado desde los STEP finales (listo para el laminador) | ✅ |
| [`pcb/PCB_PALPER.step`](pcb/PCB_PALPER.step) | Modelo 3D de la placa exportado desde KiCad (para ensamblar en Fusion) | ✅ |
| [`render/`](render) | Vistas de Fusion 360 (`vistas_fusion360.png`) y de los STL (`piezas_stl.png`) | ✅ |
| [`fusion360/`](fusion360) | **Archivos de Fusion 360 (`.f3d`)** de cada pieza, versión final (04-12-2026) | ✅ (falta el ensamblaje con la PCB) |
| [`probeta/`](probeta) | Probeta de holguras: STL, fotos y [`PROBETA_Y_HOLGURAS.md`](probeta/PROBETA_Y_HOLGURAS.md) | *PENDIENTE* |
| [`FICHA_CMF.md`](FICHA_CMF.md) | Color, material y acabado de cada pieza | Parcial |

## Lista de piezas

Nombre de archivo: `SD_BL_108_<pieza>_<cantidad>_<color>`. Medidas sacadas de los STEP (caja que encierra la pieza).

| Pieza | Archivo (STEP / STL) | Fusion 360 | Cant. | Color | Medidas (mm) | Volumen (cm³) | Qué es |
|---|---|---|---|---|---|---|---|
| 1 | `SD_BL_108_1_1_BLANCO` | `CUERPO_PALPER_VF.f3d` | 1 | Blanco | 202 × 124 × 50 | 340,7 | Cuerpo principal (carcasa con empuñaduras) |
| 2 | `SD_BL_108_2_1_NEGRO` | `TAPA_PALPER_VF.f3d` | 1 | Negro | 172 × 85 × 20 | 49,8 | Tapa del cuerpo (aberturas para los 2 módulos y la pantalla) |
| 3 | `SD_BL_108_3_1_NEGRO` | `CUERPO_JAULA_CRUZETA_VF.f3d` | 1 | Negro | 52 × 42 × 13 | 5,7 | Cuerpo de la jaula de la cruceta |
| 4 | `SD_BL_108_4_1_NEGRO` | `CUERPO_JAULA_BOTONES.f3d` | 1 | Negro | 52 × 42 × 13 | 5,7 | Cuerpo de la jaula de los botones |
| 5 | `SD_BL_108_5_1_BLANCO` (.stp) | *no incluido* | 1 | Blanco | 40 × 40 × 6 | 2,9 | Tapa de la jaula de la cruceta (`TAPA_JAULA_CRUZETA_VF`) |
| 6 | `SD_BL_108_6_1_BLANCO` | `TAPA_JAULA_BOTONES_VF.f3d` | 1 | Blanco | 40 × 40 × 6 | 4,5 | Tapa de la jaula de los botones (4 agujeros) |
| 7 | `SD_BL_108_7_2_NEGRO` | `Cruzeta_con_patas_v1.f3d` | 2 | Negro | 28 × 28 × 11 | 3,5 | Cruceta (`Cruzeta_VF`) |
| 8 | `SD_BL_108_8_8_NEGRO` | *no incluido* | 8 | Negro | 13 × 13 × 9 | 0,7 | Botón A / B / X / Y (`Botones_VF`) |
| 9 | `SD_BL_108_9_2_BLANCO` | `BOTTON_START_VF.f3d` | 2 | Blanco | 11 × 11 × 10 | 0,4 | Botón **Start** (triángulo) |
| 10 | `SD_BL_108_10_2_BLANCO` | `BOTTON_MENU_VF.f3d` | 2 | Blanco | 11 × 11 × 10 | 0,5 | Botón **Menu** (cuadrado) |
| 11 | `SD_BL_108_11_4_NEGRO` | `BUMPER_PALPER_VF.f3d` | 4 | Negro | 43 × 39 × 15 | 6,7 | Bumper L / R (`BUMPER_PALPER_VF`) |

Nombres según los archivos de diseño del equipo. Los STEP se llaman `SD_BL_108_<pieza>_<cantidad>_<color>`.

**Pendiente:** ensamblaje en Fusion 360 de la carcasa con el STEP de la PCB (`pcb/PCB_PALPER.step`), y los `.f3d` de la tapa de la jaula de la cruceta y de los botones A/B/X/Y.

**Cómo usar el STEP de la PCB en Fusion 360:** Insertar → Insertar derivado / Cargar → `pcb/PCB_PALPER.step`. La placa mide 99 × 44 mm, con agujeros M3 en (3,5; 3,5), (95,5; 3,5), (3,5; 40,5) y (95,5; 40,5) mm.
