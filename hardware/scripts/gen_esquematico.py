"""Genera PCB_PALPER.kicad_sch (formato KiCad 9) a partir de scripts/palper_diseno.py.

Uso (desde la carpeta del proyecto, con cualquier Python 3.8+):
    python scripts/gen_esquematico.py

- Copia los símbolos completos desde las librerías oficiales de KiCad 9 (no inventa geometría).
- Cada pin usado lleva un cable corto y una etiqueta global con el nombre de la red;
  GND y +3V3 usan símbolos de alimentación; los pines sin uso llevan no_connect.
- UUID deterministas (uuid5), así re-ejecutarlo no rompe la paridad con el PCB.
"""
import os
import re
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import palper_diseno as D  # noqa: E402

LIBS = os.environ.get("KICAD9_SYMBOL_DIR", r"C:\Program Files\KiCad\9.0\share\kicad\symbols")
PROYECTO = "PCB_PALPER"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NS = uuid.UUID("6b1f3c2e-6d1a-4b8e-9a51-50a1e5c0ffee")


def uid(*partes):
    return str(uuid.uuid5(NS, "/".join(str(p) for p in partes)))


def bloque(texto, inicio):
    """Devuelve el s-expr balanceado que empieza en 'inicio' (respeta cadenas)."""
    prof, i, en_cadena = 0, inicio, False
    while i < len(texto):
        c = texto[i]
        if en_cadena:
            if c == "\\":
                i += 1
            elif c == '"':
                en_cadena = False
        elif c == '"':
            en_cadena = True
        elif c == "(":
            prof += 1
        elif c == ")":
            prof -= 1
            if prof == 0:
                return texto[inicio:i + 1]
        i += 1
    raise ValueError("s-expr sin cerrar")


_cache = {}


def simbolo_lib(lib_id):
    lib, nombre = lib_id.split(":")
    if lib not in _cache:
        with open(os.path.join(LIBS, lib + ".kicad_sym"), encoding="utf-8") as f:
            _cache[lib] = f.read()
    texto = _cache[lib]
    m = re.search(r'\n\t\(symbol "%s"\n' % re.escape(nombre), texto)
    if not m:
        raise SystemExit(f"No encuentro {lib_id} en {LIBS}")
    s = bloque(texto, m.start() + 2)
    if "(extends" in s:
        raise SystemExit(f"{lib_id} usa 'extends'; no soportado por este script")
    pines = {}
    for pm in re.finditer(r'\(pin \w+ \w+\s+\(at ([-\d.]+) ([-\d.]+) (\d+)\).*?\(number "([^"]+)"', s, re.S):
        pines[pm.group(4)] = (float(pm.group(1)), float(pm.group(2)), int(pm.group(3)))
    desc = re.search(r'\(property "Description" "((?:\\.|[^"\\])*)"', s)
    bom = re.search(r"\(in_bom (yes|no)\)", s).group(1)
    board = re.search(r"\(on_board (yes|no)\)", s).group(1)
    s = s.replace('(symbol "%s"' % nombre, '(symbol "%s"' % lib_id, 1)
    return {"texto": s, "pines": pines, "desc": desc.group(1) if desc else "", "in_bom": bom, "on_board": board}


def fnum(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def efectos(oculto=False, justify=None, size=1.27):
    j = f" (justify {justify})" if justify else ""
    h = " (hide yes)" if oculto else ""
    return f"(effects (font (size {size} {size})){j}{h})"


def prop(nombre, valor, x, y, oculto=False, justify=None, rot=0):
    return f'\t\t(property "{nombre}" "{valor}" (at {fnum(x)} {fnum(y)} {rot}) {efectos(oculto, justify)})\n'


raiz_uuid = uid("raiz")
salida = []
lib_ids = sorted({c[0] for c in D.COMPONENTES.values()} | {"power:GND", "power:+3V3", "power:PWR_FLAG"})
libs = {l: simbolo_lib(l) for l in lib_ids}
contador_pwr = [0]


def simbolo(lib_id, ref, valor, x, y, rot=0, huella="", campos_extra=None):
    L = libs[lib_id]
    u = uid("sym", ref)
    es_pwr = ref.startswith("#")
    t = [f'\t(symbol (lib_id "{lib_id}") (at {fnum(x)} {fnum(y)} {rot}) (unit 1)\n'
         f'\t\t(exclude_from_sim no) (in_bom {L["in_bom"]}) (on_board {L["on_board"]}) (dnp no)\n'
         f'\t\t(uuid "{u}")\n']
    t.append(prop("Reference", ref, x + (0 if es_pwr else 0), y - (30 if lib_id.endswith("01x22") else 6), oculto=es_pwr))
    t.append(prop("Value", valor, x, y + (31 if lib_id.endswith("01x22") else 6) if not es_pwr else y + 3.81))
    t.append(prop("Footprint", huella, x, y, oculto=True))
    t.append(prop("Datasheet", "~", x, y, oculto=True))
    t.append(prop("Description", L["desc"], x, y, oculto=True))
    for k, v in (campos_extra or {}).items():
        t.append(prop(k, v, x, y, oculto=True))
    for num in sorted(L["pines"], key=lambda n: (len(n), n)):
        t.append(f'\t\t(pin "{num}" (uuid "{uid("pin", ref, num)}"))\n')
    t.append(f'\t\t(instances (project "{PROYECTO}" (path "/{raiz_uuid}" (reference "{ref}") (unit 1))))\n\t)\n')
    salida.append("".join(t))
    return u


def extremo_pin(lib_id, sx, sy, num):
    px, py, _ = libs[lib_id]["pines"][str(num)]
    return sx + px, sy - py


def cable(a, b, clave):
    salida.append(f'\t(wire (pts (xy {fnum(a[0])} {fnum(a[1])}) (xy {fnum(b[0])} {fnum(b[1])}))'
                  f' (stroke (width 0) (type default)) (uuid "{uid("wire", clave)}"))\n')


def etiqueta_global(nombre, x, y, clave):
    salida.append(f'\t(global_label "{nombre}" (shape passive) (at {fnum(x)} {fnum(y)} 180) (fields_autoplaced yes)\n'
                  f'\t\t{efectos(justify="right")}\n\t\t(uuid "{uid("glabel", clave)}")\n'
                  f'\t\t(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {fnum(x)} {fnum(y)} 0) {efectos(True, "right")})\n\t)\n')


def potencia(nombre, x, y, rot):
    contador_pwr[0] += 1
    ref = "#PWR%02d" % contador_pwr[0]
    simbolo("power:" + nombre, ref, nombre, x, y, rot)


def no_conectado(x, y, clave):
    salida.append(f'\t(no_connect (at {fnum(x)} {fnum(y)}) (uuid "{uid("nc", clave)}"))\n')


def texto(t, x, y, clave, size=1.27, justify="left"):
    salida.append(f'\t(text "{t}" (exclude_from_sim no) (at {fnum(x)} {fnum(y)} 0)\n'
                  f'\t\t{efectos(justify=justify, size=size)}\n\t\t(uuid "{uid("text", clave)}")\n\t)\n')


# Posición de cada símbolo en la hoja A4 (mm, rejilla 2.54)
HOJA = {"J1": (68.58, 78.74), "J2": (147.32, 78.74), "J15": (226.06, 45.72), "J3": (226.06, 78.74),
        "J4": (226.06, 104.14), "J5": (271.78, 45.72), "J6": (271.78, 66.04), "J7": (271.78, 91.44),
        "H1": (210.82, 160.02), "H2": (226.06, 160.02), "H3": (241.3, 160.02), "H4": (256.54, 160.02)}

for ref, (lib_id, valor, fplib, fp) in D.COMPONENTES.items():
    sx, sy = HOJA[ref]
    simbolo(lib_id, ref, valor, sx, sy, 0, f"{fplib}:{fp}")
    if ref.startswith("H"):
        continue
    redes = D.REDES.get(ref, {})
    nota = D.GPIO_J1 if ref == "J1" else D.GPIO_J2 if ref == "J2" else D.FUNCION.get(ref, {})
    for num in libs[lib_id]["pines"]:
        n = int(num)
        cx, cy = extremo_pin(lib_id, sx, sy, n)
        if n in nota:
            texto(nota[n], sx + 2.54, cy + 0.5, f"{ref}.{n}", size=1.0)
        red = redes.get(n)
        if red is None:
            no_conectado(cx, cy, f"{ref}.{n}")
            continue
        fin = (cx - 5.08, cy)
        cable((cx, cy), fin, f"{ref}.{n}")
        if red == "GND":
            potencia("GND", fin[0], fin[1], 270)
        elif red == "+3V3":
            potencia("+3V3", fin[0], fin[1], 90)
        else:
            etiqueta_global(red, fin[0], fin[1], f"{ref}.{n}")

# PWR_FLAG: indican al ERC que GND y +3V3 los alimenta el módulo ESP32 (por USB)
for i, red in enumerate(("GND", "+3V3")):
    x, y = 30.48 + i * 15.24, 160.02
    if red == "GND":
        potencia("GND", x, y, 0)
        simbolo("power:PWR_FLAG", "#FLG01", "PWR_FLAG", x, y, 0)
    else:
        potencia("+3V3", x, y - 5.08, 0)
        cable((x, y - 5.08), (x, y), "flag3v3")
        simbolo("power:PWR_FLAG", "#FLG02", "PWR_FLAG", x, y, 180)

texto("PALPER v1.1 - Mando modular ESP32-S3 (GRUPO 8)", 25.4, 22.86, "titulo", size=2.54)
texto("Modulo: ESP32-S3-DevKitC-1 N16R8 Dual Type-C en dos sockets 1x22 (cara inferior).\\n"
      "Alimentacion solo por el USB del modulo. GND y +3V3 salen de los pines del modulo.\\n"
      "Botones: firmware con INPUT_PULLUP; el boton externo cierra a GND. Sin resistencias en placa.\\n"
      "Pantalla IPS SPI 7 pines (p. ej. ST7789): SCL=IO17, SDA=IO18, RES=IO8, DC=IO9, BLK=IO10.\\n"
      "Pines no usados a proposito: strapping (IO0, IO3, IO45, IO46), TX/RX, USB (IO19/IO20),\\n"
      "PSRAM octal (IO35-IO37) y LED RGB (IO48).", 25.4, 27.94, "notas", size=1.27)
texto("Alimentacion (PWR_FLAG)", 25.4, 149.86, "flags", size=1.27)
texto("Agujeros de montaje M3", 210.82, 152.4, "agujeros", size=1.27)

cabecera = (f'(kicad_sch\n\t(version 20250114)\n\t(generator "eeschema")\n\t(generator_version "9.0")\n'
            f'\t(uuid "{raiz_uuid}")\n\t(paper "A4")\n'
            f'\t(title_block (title "PALPER_PCB") (date "2026-10-19") (rev "1.1") (company "GRUPO 8")\n'
            f'\t\t(comment 1 "Rediseno de PALPER v1.0: esquematico real, plano GND en B.Cu, sin vias"))\n'
            f'\t(lib_symbols\n' + "".join("\t\t" + libs[l]["texto"].replace("\n", "\n\t") + "\n" for l in lib_ids) + "\t)\n")
pie = '\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)\n'

with open(os.path.join(RAIZ, PROYECTO + ".kicad_sch"), "w", encoding="utf-8", newline="\n") as f:
    f.write(cabecera + "".join(salida) + pie)
print("Esquematico generado:", os.path.join(RAIZ, PROYECTO + ".kicad_sch"))
