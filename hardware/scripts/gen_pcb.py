"""Genera PCB_PALPER.kicad_pcb (KiCad 9) desde el esquemático y scripts/palper_diseno.py.

Uso (desde la carpeta del proyecto, con KiCad cerrado):
    python scripts/gen_esquematico.py
    "C:\\Program Files\\KiCad\\9.0\\bin\\python.exe" scripts/gen_pcb.py
    set KICAD_CLI=C:\\Program Files\\KiCad\\9.0\\bin\\kicad-cli.exe
    python scripts/verificar.py .

Pasos: exporta la netlist con kicad-cli 9, crea el contorno (99 x 44 mm, r = 2.5 mm), carga las
huellas oficiales, las coloca y bloquea, aplica las reglas DFM, dibuja las pistas de palper_diseno.py
(todas en F.Cu, sin vías), crea el plano GND en B.Cu, añade la serigrafía y guarda.
Todo es determinista: re-ejecutarlo produce el mismo PCB.
"""
import json
import os
import re
import subprocess
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import palper_diseno as D  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROYECTO = "PCB_PALPER"
KICAD = r"C:\Program Files\KiCad\9.0"
CLI = os.environ.get("KICAD_CLI", os.path.join(KICAD, "bin", "kicad-cli.exe"))
FP_DIR = os.environ.get("KICAD9_FOOTPRINT_DIR", os.path.join(KICAD, "share", "kicad", "footprints"))
SCH = os.path.join(RAIZ, PROYECTO + ".kicad_sch")
PCB = os.path.join(RAIZ, PROYECTO + ".kicad_pcb")
PRO = os.path.join(RAIZ, PROYECTO + ".kicad_pro")
NET = os.path.join(RAIZ, "verificacion", PROYECTO + ".net")

OX, OY = D.OFFSET
mm = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))


# 1. Netlist del esquemático -------------------------------------------------------------
os.makedirs(os.path.dirname(NET), exist_ok=True)
subprocess.run([CLI, "sch", "export", "netlist", "-o", NET, SCH], check=True, capture_output=True)
with open(NET, encoding="utf-8") as f:
    netlist = f.read()

comps = {}
for m in re.finditer(r'\(comp \(ref "([^"]+)"\)(.*?)\n\s*\(tstamps "([^"]+)"\)\)', netlist, re.S):
    cuerpo = m.group(2)
    desc = re.search(r'\(description "((?:\\.|[^"\\])*)"\)', cuerpo)
    comps[m.group(1)] = {"uuid": m.group(3), "desc": desc.group(1) if desc else ""}
pad_red = {}
for trozo in netlist.split("(net (code ")[1:]:
    nombre = re.search(r'\(name "([^"]+)"\)', trozo).group(1)
    for n in re.finditer(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', trozo):
        pad_red[(n.group(1), n.group(2))] = nombre
faltan = set(D.COMPONENTES) - set(comps)
if faltan:
    sys.exit(f"Faltan en la netlist: {faltan}. Ejecuta antes scripts/gen_esquematico.py")

# 2. Placa nueva ---------------------------------------------------------------------------
if os.path.exists(PCB):
    os.remove(PCB)
board = pcbnew.NewBoard(PCB)
board.SetCopperLayerCount(2)
ds = board.GetDesignSettings()
ds.SetAuxOrigin(P(0, 0))
ds.SetGridOrigin(P(0, 0))

redes = {}
for nombre in sorted(set(pad_red.values())):
    ni = pcbnew.NETINFO_ITEM(board, nombre)
    board.Add(ni)
    redes[nombre] = ni

# 3. Contorno: rectángulo 99 x 44 con esquinas r = 2.5 ------------------------------------
W, H, R = D.PLACA["ancho"], D.PLACA["alto"], D.PLACA["radio"]
k = R * (1 - 2 ** -0.5)


def linea(a, b, capa=pcbnew.Edge_Cuts, ancho=0.05):
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*a))
    s.SetEnd(P(*b))
    s.SetLayer(capa)
    s.SetWidth(mm(ancho))
    board.Add(s)


def arco(a, medio, b):
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
    s.SetArcGeometry(P(*a), P(*medio), P(*b))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(mm(0.05))
    board.Add(s)


linea((R, 0), (W - R, 0))
arco((W - R, 0), (W - k, k), (W, R))
linea((W, R), (W, H - R))
arco((W, H - R), (W - k, H - k), (W - R, H))
linea((W - R, H), (R, H))
arco((R, H), (k, H - k), (0, H - R))
linea((0, H - R), (0, R))
arco((0, R), (k, k), (R, 0))

# 4. Huellas -------------------------------------------------------------------------------
huellas = {}
for ref, (lib_sym, valor, fplib, fpname) in D.COMPONENTES.items():
    fp = pcbnew.FootprintLoad(os.path.join(FP_DIR, fplib + ".pretty"), fpname)
    if fp is None:
        sys.exit(f"No encuentro la huella {fplib}:{fpname}")
    fp.SetParent(board)
    fp.SetFPIDAsString(f"{fplib}:{fpname}")
    fp.SetReference(ref)
    fp.SetValue(valor)
    fp.SetPath(pcbnew.KIID_PATH("/" + comps[ref]["uuid"]))
    fp.GetFieldByName("Description").SetText(comps[ref]["desc"]) if fp.GetFieldByName("Description") else None
    x, y, direc, cara, bloqueada = D.COLOCACION[ref]
    board.Add(fp)
    if cara == "B":
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    if direc is not None:
        fp.SetOrientationDegrees(D.ROTACION[ref])
        p1 = [p for p in fp.Pads() if p.GetNumber() == "1"][0]
        p2 = [p for p in fp.Pads() if p.GetNumber() == "2"][0]
        v = p2.GetPosition() - p1.GetPosition()
        largo = (v.x ** 2 + v.y ** 2) ** 0.5
        got = (round(v.x / largo), round(v.y / largo))
        if got != tuple(direc):
            sys.exit(f"{ref}: la rotación {D.ROTACION[ref]} da la dirección {got}, se esperaba {direc}")
        fp.SetPosition(fp.GetPosition() + (P(x, y) - p1.GetPosition()))
    else:
        fp.SetPosition(P(x, y))
    fp.SetLocked(bloqueada)
    for pad in fp.Pads():
        red = pad_red.get((ref, pad.GetNumber()))
        if red:
            pad.SetNet(redes[red])
    huellas[ref] = fp

# 5. Pistas (F.Cu) ---------------------------------------------------------------------------
centros = {}
for ref, fp in huellas.items():
    for pad in fp.Pads():
        q = pad.GetPosition()
        centros[(round(pcbnew.ToMM(q.x) - OX, 2), round(pcbnew.ToMM(q.y) - OY, 2))] = pad.GetNetname()
for red, ancho, pts in D.PISTAS:
    for extremo in (pts[0], pts[-1]):
        clave = (round(extremo[0], 2), round(extremo[1], 2))
        if centros.get(clave) != red:
            sys.exit(f"Pista {red}: el extremo {extremo} no cae en un pad de esa red ({centros.get(clave)})")
    for a, b in zip(pts, pts[1:]):
        dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1])
        if not (dx < 1e-6 or dy < 1e-6 or abs(dx - dy) < 0.02):
            sys.exit(f"Pista {red}: tramo {a}->{b} no es de 0/45/90 grados")
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(*a))
        t.SetEnd(P(*b))
        t.SetWidth(mm(ancho))
        t.SetLayer(pcbnew.F_Cu)
        t.SetNet(redes[red])
        board.Add(t)

# 6. Plano de masa en B.Cu ---------------------------------------------------------------------
zona = pcbnew.ZONE(board)
zona.SetLayer(pcbnew.B_Cu)
zona.SetNet(redes["GND"])
zona.SetZoneName("GND_B")
contorno = zona.Outline()
contorno.NewOutline()
for x, y in ((0, 0), (W, 0), (W, H), (0, H)):
    contorno.Append(mm(OX + x), mm(OY + y))
zona.SetLocalClearance(mm(0.2))
zona.SetMinThickness(mm(0.2))
zona.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
zona.SetThermalReliefGap(mm(0.25))
zona.SetThermalReliefSpokeWidth(mm(0.25))
zona.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
zona.SetAssignedPriority(0)
board.Add(zona)

# 7. Serigrafía ---------------------------------------------------------------------------------
def texto(t, x, y, capa=pcbnew.F_SilkS, alto=1.0, grosor=0.15, rot=0, just=0):
    g = pcbnew.PCB_TEXT(board)
    g.SetText(t)
    g.SetLayer(capa)
    g.SetPosition(P(x, y))
    g.SetTextSize(pcbnew.VECTOR2I(mm(alto), mm(alto)))
    g.SetTextThickness(mm(grosor))
    g.SetTextAngleDegrees(rot)
    if just < 0:
        g.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    elif just > 0:
        g.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    if capa == pcbnew.B_SilkS:
        g.SetMirrored(True)
    board.Add(g)


def campo_ref(ref, x, y, visible=True, rot=0):
    f = huellas[ref].Reference()
    f.SetVisible(visible)
    f.SetPosition(P(x, y))
    f.SetTextAngleDegrees(rot)
    f.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))
    f.SetTextThickness(mm(0.15))


texto("PALPER v1.1", 9.0, 40.4, alto=1.5, grosor=0.25, just=-1)
texto("GRUPO 8 - rev B", 9.0, 42.4, just=-1)
for i, nombre in enumerate(("GND", "VCC", "SCL", "SDA", "RES", "DC", "BLK")):
    texto(nombre, 41.88 + 2.54 * i, 1.95, rot=90)
campo_ref("J15", 38.5, 5.0)
texto("LCD", 38.5, 2.6)
texto("J3 CRUCETA", 13.5, 29.0, just=-1)
texto("1:UP 2:DN 3:IZQ", 13.5, 30.7, just=-1)
texto("4:DER 5:GND", 13.5, 32.4, just=-1)
texto("J4 ACCION", 85.5, 29.0, just=1)
texto("1:A 2:B 3:X", 85.5, 30.7, just=1)
texto("4:Y 5:GND", 85.5, 32.4, just=1)
texto("J5 BUMPER L", 13.75, 13.6)
texto("J6 BUMPER R", 85.25, 13.6)
texto("J7 1:START 2:MENU", 56.6, 38.2, just=-1)
texto("3:libre 4:GND", 56.6, 39.9, just=-1)
for ref in ("J3", "J4", "J5", "J6", "J7"):
    campo_ref(ref, *{"J3": (13.5, 29.0), "J4": (85.5, 29.0), "J5": (13.75, 13.6),
                     "J6": (85.25, 13.6), "J7": (56.6, 38.2)}[ref], visible=False)
# Cara inferior (módulo ESP32): referencias, pin 1 y sentido del USB
campo_ref("J1", 19.6, 9.75)
campo_ref("J2", 19.6, 34.25)
texto("ESP32-S3 N16R8 (componentes hacia abajo)", 49.5, 20.5, capa=pcbnew.B_SilkS)
texto("J1: 3V3 ... 5V GND   |   J2: GND TX RX ... GND", 49.5, 22.5, capa=pcbnew.B_SilkS)
# Textos espejados: se leen mirando la cara inferior, donde la antena queda a la derecha y el USB a la izquierda
texto("PIN 1 / ANTENA ->", 23.0, 12.4, capa=pcbnew.B_SilkS, just=-1)
texto("PIN 1", 23.0, 31.6, capa=pcbnew.B_SilkS, just=-1)
texto("<- USB", 76.3, 25.5, capa=pcbnew.B_SilkS, just=1)
for ref in ("H1", "H2", "H3", "H4"):
    huellas[ref].Reference().SetVisible(False)

# 8. Guardar (el relleno se hace en el paso 10, ya con las reglas DFM cargadas) -------------------
pcbnew.SaveBoard(PCB, board)

# 9. Reglas DFM (sección 7 de la especificación) en el .kicad_pro --------------------------------
with open(PRO, encoding="utf-8") as f:
    pro = json.load(f)
dset = pro.setdefault("board", {}).setdefault("design_settings", {})
dset.setdefault("rules", {}).update({
    "min_clearance": 0.2, "min_track_width": 0.2, "min_via_diameter": 0.6, "min_via_annular_width": 0.15,
    "min_through_hole_diameter": 0.3, "min_copper_edge_clearance": 0.3, "min_hole_to_hole": 0.25,
    "min_hole_clearance": 0.25, "min_text_height": 1.0, "min_text_thickness": 0.15, "min_silk_clearance": 0.0,
})
defaults = dset.setdefault("defaults", {})
defaults.update({"silk_text_size_h": 1.0, "silk_text_size_v": 1.0, "silk_text_thickness": 0.15,
                 "silk_line_width": 0.15, "board_outline_line_width": 0.05})
dset["track_widths"] = [0.0, 0.25, 0.4]
dset["via_dimensions"] = [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.6, "drill": 0.3}]
ns = pro.setdefault("net_settings", {})
base = next((c for c in ns.get("classes", []) if c.get("name") == "Default"), {"name": "Default"})
base.update({"clearance": 0.2, "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3})
potencia = dict(base, name="Potencia", track_width=0.4, priority=0)
ns["classes"] = [base, potencia]
ns["netclass_patterns"] = [{"netclass": "Potencia", "pattern": "+3V3"}]
with open(PRO, "w", encoding="utf-8") as f:
    json.dump(pro, f, indent=2)

# 10. Recargar con las reglas del .kicad_pro, rellenar el plano GND y guardar ---------------------
board = pcbnew.LoadBoard(PCB)
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(PCB, board)

n_pistas = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_TRACK")
n_vias = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA")
largo = sum(pcbnew.ToMM(t.GetLength()) for t in board.GetTracks() if t.GetClass() == "PCB_TRACK")
print(f"PCB generado: {PCB}\n  segmentos={n_pistas} vias={n_vias} longitud total={largo:.1f} mm")