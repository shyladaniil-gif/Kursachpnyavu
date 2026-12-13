#!/usr/bin/env python3
"""Build a compact A3-ready variant of the class diagram from diagram.typ.

All classes/attributes/methods come from google_drive/diagram.typ unchanged in
meaning; for print at A3 the signatures are reduced to member names, overloads
are merged, the long accessor/setter runs are collapsed into one «get/set»
line, and the layout is re-arranged into eight subsystems.

Output: stp/diagram_a3.typ  (+ stp/sheet_diagram.typ that frames it)
"""
import ast, re

SRC = "../../google_drive/diagram.typ"
OUT = "../diagram_a3.typ"
SHEET = "../sheet_diagram.typ"

# ------------------------------------------------------------------ parsing
def parse_args(body):
    body = re.sub(r'(\d)pt', r'\1', body)
    body = re.sub(r'\bnone\b', 'None', body)
    body = re.sub(r'\btrue\b', 'True', body)
    body = re.sub(r'\bfalse\b', 'False', body)
    return ast.literal_eval("(" + body + ")")

classes = {}
for line in open(SRC, encoding="utf-8"):
    s = line.strip()
    if not s.startswith("_class("):
        continue
    (x, y, cw, ch, stereo, show_stereo, tmpl, name, is_abs, letter,
     hide_attrs, attrs, methods) = parse_args(s[len("_class("):-1])
    classes[name] = dict(stereo=stereo, abstract=is_abs, letter=letter,
                         attrs=attrs, methods=methods)

# --------------------------------------------------------------- shortening
def short(text):
    if text[:2] in ("+ ", "- ", "# "):
        sign, rest = text[0], text[2:]
        base = rest.split("(", 1)[0].strip()
        return f"{sign} {base}" + ("()" if "(" in rest else "")
    return text

GETSET = re.compile(r"^(get|set)[A-Z_]")
def make_members(name):
    c = classes[name]
    attrs = [a[0] for a in c["attrs"]]
    seen, meths = set(), []
    for m in c["methods"]:
        t = short(m[0])
        base = t[2:]
        if GETSET.match(base):
            continue
        tag = t + (" {static}" if m[1] else "") + (" {abstract}" if m[2] else "")
        if tag not in seen:
            seen.add(tag)
            meths.append(tag)
    props = [a.split(":")[0].replace("+ ", "").replace("- ", "").replace("# ", "").strip()
             for a in attrs]
    if any(GETSET.match("get" + p[:1].upper() + p[1:]) for p in props) or \
       any(m[0][2:].startswith(("get", "set")) for m in c["methods"]):
        meths.insert(0, "+ get/set полей")
    return attrs, meths

# ------------------------------------------------------------------ layout
# groups: (title, [[class,...], ...]) laid out vertically; groups flow in columns
GROUPS = [
    ("Иерархия транспортных средств", [
        ["Vehicle"], ["Car"], ["TaxiCar"], ["SedanTaxi", "MinivanTaxi", "ElectricTaxi"],
    ]),
    ("Контейнер на двоичном дереве поиска", [
        ["Container"], ["Iterator"], ["Container::Node", "CarItem"], ["Algorithm"],
    ]),
    ("Логика таксопарка", [
        ["TaxiPark"], ["TaxiPark::Stats", "TaxiPark::UndoAction"], ["Date", "Trip"],
    ]),
    ("Файловый ввод-вывод", [
        ["FileStore"],
        ["FileHeader", "IndexHeader", "IndexEntry", "TripHeader"],
        ["RawRecord", "RawTrip"],
    ]),
    ("Исключения", [
        ["MyException"], ["Exc_container", "Exc_file"], ["Exc_input", "Exc_undo"],
    ]),
    ("Служебные структуры", [
        ["anonymous_namespace{TaxiPark.cpp}::Accumulator", "std::formatter<Date>"],
    ]),
]
COLUMNS = [[0], [1], [2, 5], [3, 4]]

# ---- точный замер ширин по реальному шрифту (DejaVu Serif, метрики Times-подобные)
from PIL import ImageFont
_FONT_PATHS = {
    False: "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    True: "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
}
import os
_cache = {}
def _font(bold, px=200):
    key = (bold, px)
    if key not in _cache:
        path = _FONT_PATHS[bold]
        if not os.path.exists(path):
            path = _FONT_PATHS[False]
        _cache[key] = ImageFont.truetype(path, px)
    return _cache[key]

def tw(s, size, bold=False):
    """ширина строки в pt для кегля size (pt)"""
    if not s:
        return 0.0
    px = 400
    f = _font(bold, px)
    w = f.getlength(s)          # в пикселях при px=400
    return w / px * size

F_ATTR, F_METH, F_NAME, F_STEREO = 5.4, 5.4, 6.0, 4.8
ROW_H, PADX, PADY = 7.9, 2.2, 1.4

def display(name):
    return name.split("::")[-1] if name.startswith("anonymous") else name

boxes = {}
for name in classes:
    attrs, meths = make_members(name)
    FONT_PT = 6.3                     # кегль, которым Typst рисует строки класса
    widths = [tw(display(name), FONT_PT, bold=True) * F_NAME / FONT_PT]
    if classes[name]["stereo"]:
        widths.append(tw(classes[name]["stereo"], FONT_PT) * F_STEREO / FONT_PT)
    widths += [tw(a, FONT_PT) for a in attrs] + [tw(m, FONT_PT) for m in meths]
    w = max(widths) * 1.04 + 2 * PADX + 8
    nh = 1 + (1 if classes[name]["stereo"] else 0)
    h = 2 * PADY + ROW_H * nh + 0.6 + ROW_H * max(1, len(attrs)) + 0.6 + ROW_H * max(1, len(meths)) + 1
    boxes[name] = dict(w=w, h=h, attrs=attrs, meths=meths)

# group metrics
GAPX, GAPY, GPAD, GCAP = 9.0, 7.5, 5.0, 15.0
def row_w(items):
    return sum(boxes[n]["w"] for n in items) + GAPX * (len(items) - 1)
gmet = []
for title, rows in GROUPS:
    w = max(row_w(r) for r in rows) + 2 * GPAD
    h = GCAP
    for i, r in enumerate(rows):
        h += max(boxes[n]["h"] for n in r) + (GAPY if i < len(rows) - 1 else 0)
    h += GPAD
    gmet.append((w, h))

VGAP, HGAP, MARGIN = 9.0, 13.0, 0.0
COLW = [max(gmet[g][0] for g in col) for col in COLUMNS]
COLH = [sum(gmet[g][1] for g in col) + VGAP * (len(col) - 1) for col in COLUMNS]
W = sum(COLW) + HGAP * (len(COLUMNS) - 1)
H = max(COLH)

origin = {}
cx = 0.0
for ci, col in enumerate(COLUMNS):
    cy = 0.0
    for g in col:
        gw, gh = gmet[g]
        title, rows = GROUPS[g]
        ry = cy + GCAP + GPAD
        for ri, r in enumerate(rows):
            rx = cx + GPAD + (gw - 2 * GPAD - row_w(r)) / 2
            for n in r:
                origin[n] = (rx, ry, boxes[n]["w"], boxes[n]["h"])
                rx += boxes[n]["w"] + GAPX
            ry += max(boxes[n]["h"] for n in r) + GAPY
        # drawer groups carry their own frame at draw time
        GROUPS[g] = (title, rows, (cx, cy, gw, gh))
        cy += gh + VGAP
    cx += COLW[ci] + HGAP

# ------------------------------------------------------------------ edges
def cnt(name, side, frac=0.5):
    x, y, w, h = origin[name]
    if side == "top": return (x + w * frac, y)
    if side == "bottom": return (x + w * frac, y + h)
    if side == "left": return (x, y + h * frac)
    return (x + w, y + h * frac)

def gutter_right(a, b):
    ax, ay, aw, ah = origin[a]
    bx, by, bw, bh = origin[b]
    return ax + aw + (bx - (ax + aw)) / 2

E = []
def down(a, b, fa=0.5, fb=0.5, dy=GAPY / 2):
    x1, y1 = cnt(a, "bottom", fa)
    x2, y2 = cnt(b, "top", fb)
    yc = y1 + (y2 - y1) * 0.5
    return [(x1, y1), (x1, yc), (x2, yc), (x2, y2)]

def up(a, b, fa=0.5, fb=0.5):
    x1, y1 = cnt(a, "top", fa)
    x2, y2 = cnt(b, "bottom", fb)
    yc = y1 - (y1 - y2) / 2
    return [(x1, y1), (x1, yc), (x2, yc), (x2, y2)]

def sideways(a, b, fa=0.5, fb=0.5, side="right"):
    x1, y1 = cnt(a, "right" if side == "right" else "left", fa)
    x2, y2 = cnt(b, "left" if side == "right" else "right", fb)
    xc = (x1 + x2) / 2
    return [(x1, y1), (xc, y1), (xc, y2), (x2, y2)]

E.append(("inherit", up("Car", "Vehicle", 0.42, 0.42)))
E.append(("inherit", up("TaxiCar", "Car", 0.5, 0.5)))
tx = cnt("TaxiCar", "bottom", 0.5)[1]
ch = [tx + 3.0, tx + 6.5, tx + 10.0]
for i, child in enumerate(("SedanTaxi", "MinivanTaxi", "ElectricTaxi")):
    p0 = cnt("TaxiCar", "bottom", 0.18 + 0.32 * i)
    p2 = cnt(child, "top", 0.5)
    E.append(("inherit", [(p0[0], p0[1]), (p0[0], ch[i]), (p2[0], ch[i]), p2]))
E.append(("compose", sideways("CarItem", "TaxiCar", 0.3, 0.55, side="left")))
E.append(("compose", [(cnt("TaxiCar", "right", 0.5)[0], cnt("TaxiCar", "right", 0.5)[1]),
                      (cnt("Date", "top", 0.5)[0], cnt("TaxiCar", "right", 0.5)[1]),
                      cnt("Date", "top", 0.5)]))
E.append(("compose", sideways("Trip", "Date")))
E.append(("compose", up("Container", "Iterator", 0.45, 0.45)))
E.append(("compose", down("Container", "Container::Node", 0.65, 0.5)))
E.append(("dep", down("Container", "Algorithm", 0.2, 0.5)))
gx = gutter_right("Container", "CarItem")
E.append(("dep", [(cnt("Container", "left", 0.85)[0], cnt("Container", "left", 0.85)[1]),
                  (cnt("Container", "left", 0.85)[0] - 10, cnt("Container", "left", 0.85)[1]),
                  (cnt("Container", "left", 0.85)[0] - 10, cnt("CarItem", "left", 0.5)[1]),
                  cnt("CarItem", "left", 0.5)]))
E.append(("compose", down("TaxiPark", "TaxiPark::Stats", 0.28, 0.5)))
E.append(("compose", down("TaxiPark", "TaxiPark::UndoAction", 0.72, 0.5)))
E.append(("compose", [(cnt("TaxiPark", "left", 0.3)[0], cnt("TaxiPark", "left", 0.3)[1]),
                      (cnt("TaxiPark", "left", 0.3)[0] - 12, cnt("TaxiPark", "left", 0.3)[1]),
                      (cnt("TaxiPark", "left", 0.3)[0] - 12, cnt("Container", "right", 0.6)[1]),
                      cnt("Container", "right", 0.6)]))
E.append(("compose", [(cnt("TaxiPark", "left", 0.62)[0], cnt("TaxiPark", "left", 0.62)[1]),
                      (cnt("TaxiPark", "left", 0.62)[0] - 22, cnt("TaxiPark", "left", 0.62)[1]),
                      (cnt("TaxiPark", "left", 0.62)[0] - 22, cnt("Trip", "right", 0.5)[1]),
                      cnt("Trip", "right", 0.5)]))
E.append(("dep", sideways("TaxiPark", "FileStore", 0.15, 0.4)))
E.append(("dep", [(cnt("FileStore", "left", 0.75)[0], cnt("FileStore", "left", 0.75)[1]),
                  (cnt("FileStore", "left", 0.75)[0] - 8, cnt("FileStore", "left", 0.75)[1]),
                  (cnt("FileStore", "left", 0.75)[0] - 8, cnt("TaxiPark", "right", 0.7)[1]),
                  cnt("TaxiPark", "right", 0.7)]))
for child, fr in (("FileHeader", 0.2), ("IndexHeader", 0.4), ("IndexEntry", 0.6)):
    E.append(("dep", down("FileStore", child, fr, 0.5)))
fx, fy, fw, fh = origin["FileStore"]
for child, fr in (("RawRecord", 0.75), ("RawTrip", 0.88), ("TripHeader", 0.99)):
    p0 = cnt("FileStore", "bottom", min(fr, 0.99))
    p2 = cnt(child, "right", 0.5)
    E.append(("dep", [(p0[0], p0[1]), (p0[0], p0[1] + 9), (p2[0] + 6, p0[1] + 9),
                      (p2[0] + 6, p2[1]), p2]))
acc = "anonymous_namespace{TaxiPark.cpp}::Accumulator"
E.append(("dep", [(cnt("TaxiPark", "bottom", 0.9)[0], cnt("TaxiPark", "bottom", 0.9)[1]),
                  (cnt("TaxiPark", "bottom", 0.9)[0], cnt(acc, "top", 0.2)[1] - 6),
                  (cnt(acc, "top", 0.2)[0], cnt(acc, "top", 0.2)[1] - 6),
                  cnt(acc, "top", 0.2)]))
E.append(("dep", [(cnt("TaxiPark", "right", 0.9)[0], cnt("TaxiPark", "right", 0.9)[1]),
                  (cnt("std::formatter<Date>", "top", 0.5)[0], cnt("TaxiPark", "right", 0.9)[1]),
                  cnt("std::formatter<Date>", "top", 0.5)]))
E.append(("inherit", down("MyException", "Exc_container", 0.3, 0.5)))
E.append(("inherit", down("MyException", "Exc_file", 0.7, 0.5)))
E.append(("inherit", down("Exc_container", "Exc_input", 0.5, 0.5)))
E.append(("inherit", down("Exc_file", "Exc_undo", 0.5, 0.5)))

# ------------------------------------------------------------------ output
def fm(v):
    return f"{v:.2f}pt"

def tup(items):
    parts = [s.replace('\\', '\\\\').replace('"', '\\"') for s in items]
    if not parts:
        return "()"
    if len(parts) == 1:
        return f'("{parts[0]}",)'
    return "(" + ", ".join(f'"{p}"' for p in parts) + ")"

L = []
L.append("// Компактная диаграмма классов (формат А3) — пересобрана из diagram.typ.")
L.append("// Состав классов, полей и методов — по diagram.typ; сигнатуры сокращены")
L.append("// до имён методов, перегрузки объединены, геттеры/сеттеры свёрнуты.")
L.append("")
L.append('#let _row(body, align-to: left) = block(width: 100%, height: ' + fm(ROW_H) + ', inset: 0pt, clip: false, align(align-to + horizon, body))')
L.append('#let _badge(l) = box(baseline: 18%, circle(radius: 2.4pt, fill: rgb("#add1b2"), stroke: 0.4pt + black, align(center + horizon, text(size: 3.6pt, weight: "bold", l))))')
CLS = """#let _class(x, y, cw, ch, stereo, is-abstract, name, attrs, methods, letter: none) = place(dx: x, dy: y, block(
  width: cw, height: ch, stroke: 0.35pt + black, fill: white, clip: true, inset: 0.4pt,
  stack(
    block(width: 100%, fill: white, inset: (y: 1.2pt), spacing: 0pt, {
      if stereo != none { _row(align-to: center, text(size: STEREO_PT, stereo)) }
      _row(align-to: center, {
        if letter != none { _badge(letter); h(0.25em) }
        text(size: NAME_PT, weight: "bold", style: if is-abstract { "italic" } else { "normal" }, name)
      })
    }),
    block(width: 100%, height: 0.4pt, fill: black),
    block(width: 100%, inset: (y: 1.2pt), spacing: 0pt, {
      if attrs.len() == 0 { _row[] } else { for t in attrs { _row(t) } }
    }),
    block(width: 100%, height: 0.4pt, fill: black),
    block(width: 100%, inset: (y: 1.2pt), spacing: 0pt, {
      if methods.len() == 0 { _row[] } else { for t in methods { _row(t) } }
    }),
  ),
))"""
CLS = CLS.replace("STEREO_PT", fm(F_STEREO)).replace("NAME_PT", fm(F_NAME))
L.append(CLS)
L.append('#let _zone(x, y, w, h, caption) = place(dx: x, dy: y, block(width: w, height: h, stroke: (paint: rgb("#8a8a8a"), thickness: 0.5pt, dash: (3pt, 2pt)), fill: none, radius: 1pt, place(dx: 5pt, dy: 1.5pt, block(fill: white, inset: (x: 2pt), text(size: 6.8pt, weight: "bold", fill: rgb("#222222"), caption)))))')
L.append('#let _edge(dash, ..pts) = { let p = pts.pos()\n  for i in range(p.len() - 1) { place(line(start: p.at(i), end: p.at(i + 1), stroke: (paint: black, thickness: 0.35pt, dash: dash))) } }')
L.append('#let _head(filled, ..pts) = place(polygon(fill: if filled { black } else { white }, stroke: 0.35pt + black, ..pts))')
L.append('#let _open(a, tip, b) = { _edge(none, a, tip); _edge(none, tip, b) }')
L.append("")
L.append("#let diagram() = box(width: %s, height: %s, {" % (fm(W), fm(H)))
L.append('  set text(font: ("Liberation Serif",), size: %s, lang: "ru")' % fm(6.3))
L.append("  set block(spacing: 0pt)")
for title, rows, (gx, gy, gw, gh) in GROUPS:
    L.append(f'  _zone({fm(gx)}, {fm(gy)}, {fm(gw)}, {fm(gh)}, "{title}")')
for name in classes:
    x, y, w, h = origin[name]
    c = classes[name]
    stereo = f'"{c["stereo"]}"' if c["stereo"] else "none"
    letter = f', letter: "{c["letter"]}"' if c["letter"] else ""
    L.append(f'  _class({fm(x)}, {fm(y)}, {fm(w)}, {fm(h)}, {stereo}, '
             f'{"true" if c["abstract"] else "false"}, "{display(name)}", '
             f'{tup(boxes[name]["attrs"])}, {tup(boxes[name]["meths"])}{letter})')

def unit(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = (dx * dx + dy * dy) ** 0.5 or 1.0
    return (dx / n, dy / n)

for kind, pts in E:
    seq = ", ".join(f"({fm(a)}, {fm(b)})" for a, b in pts)
    if kind == "compose":
        tip = pts[0]
        d = unit(pts[1], pts[0])
        px, py = -d[1], d[0]
        LEN, HALF = 6.0, 1.5
        m1 = (tip[0] + d[0] * LEN / 2 + px * HALF, tip[1] + d[1] * LEN / 2 + py * HALF)
        m2 = (tip[0] + d[0] * LEN / 2 - px * HALF, tip[1] + d[1] * LEN / 2 - py * HALF)
        en = (tip[0] + d[0] * LEN, tip[1] + d[1] * LEN)
        L.append(f"  _edge(none, {seq})")
        L.append(f"  _head(true, ({fm(tip[0])}, {fm(tip[1])}), ({fm(m1[0])}, {fm(m1[1])}), ({fm(en[0])}, {fm(en[1])}), ({fm(m2[0])}, {fm(m2[1])}))")
    else:
        tip = pts[-1]
        d = unit(pts[-2], pts[-1])
        px, py = -d[1], d[0]
        LEN, HALF = (4.0, 2.0) if kind == "inherit" else (3.2, 1.5)
        a_ = (tip[0] - d[0] * LEN + px * HALF, tip[1] - d[1] * LEN + py * HALF)
        b_ = (tip[0] - d[0] * LEN - px * HALF, tip[1] - d[1] * LEN - py * HALF)
        dash = "none" if kind == "inherit" else "(2.4pt, 1.4pt)"
        L.append(f"  _edge({dash}, {seq})")
        if kind == "inherit":
            L.append(f"  _head(false, ({fm(tip[0])}, {fm(tip[1])}), ({fm(a_[0])}, {fm(a_[1])}), ({fm(b_[0])}, {fm(b_[1])}))")
        else:
            L.append(f"  _open(({fm(a_[0])}, {fm(a_[1])}), ({fm(tip[0])}, {fm(tip[1])}), ({fm(b_[0])}, {fm(b_[1])}))")
L.append("})")
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")

# framed A3 sheet
sheet = f'''#import "gost_sheet.typ": sheet
#import "diagram_a3.typ": diagram

#sheet(
  diagram(),
  w: 420, h: 297,
  designation: "ГУИР.550503.001 РР",
  title1: "Учет автомобилей",
  title2: "Диаграмма классов",
  liter: "Т",
  sheets: "1",
  doc-dev: "Шило",
  doc-check: "Ковальчук",
  doc-org: "ЭВМ, гр. 550503",
  top-label: "ГУИР.550503.001 РР",
)
'''
open(SHEET, "w", encoding="utf-8").write(sheet)
print("diagram", round(W, 1), "x", round(H, 1), "pt")
print("box inside frame:", round((420 - 20 - 5) * 72 / 25.4, 1), "x", round((297 - 5 - 5) * 72 / 25.4, 1))
