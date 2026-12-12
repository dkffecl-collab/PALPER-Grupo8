# /hardware — Placa PALPER v1.1

| Archivo / carpeta | Qué es |
|---|---|
| [`kicad/`](kicad) | Proyecto KiCad 9: `PCB_PALPER.kicad_pro`, `.kicad_sch` (esquemático) y `.kicad_pcb` (placa) |
| [`produccion/`](produccion) | Paquete enviado a JLCPCB: `PCB_PALPER_JLCPCB.zip` y los Gerbers + taladros sueltos en `gerbers/` |
| [`BOM.csv`](BOM.csv) | Lista de materiales de la placa (con MPN de los conectores JST) |
| [`BOM_completo.csv`](BOM_completo.csv) | Lista de materiales de todo el mando (placa, módulo, pantalla, botones, cables) |
| [`netlist.csv`](netlist.csv) | Cada red con su componente y pin |
| [`CAMBIOS.md`](CAMBIOS.md) | Historial de versiones (v1.0 → v1.1 y firmware) |
| [`bring-up/`](bring-up) | Puesta en marcha: mediciones, prueba de los 12 botones y fotos macro |
| [`verificacion/`](verificacion) | Reportes ERC/DRC, capas en SVG, esquemático en SVG y renders 3D |
| [`scripts/`](scripts) | Scripts Python que generan el esquemático y la placa, y el verificador |
| [`especificacion/`](especificacion) | Especificación de la placa, decisiones detalladas y el método de trabajo por fases |

**Pedido en JLCPCB:** 2 capas · FR-4 · 1,6 mm · HASL · sin ensamblaje · subir `produccion/PCB_PALPER_JLCPCB.zip`.

**Para abrir:** KiCad 9 o 10 → abrir `kicad/PCB_PALPER.kicad_pro`.
