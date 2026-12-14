# -*- coding: utf-8 -*-
"""Перенос диаграммы классов из diagram.typ (Diagramator) в Visio-файл
6_Диаграмма_классов_А1_ГУИР.550503.001_РР.vsdx: рамка/штамп сохраняются,
старая диаграмма заменяется новой. Макет блоков — как в diagram.typ
(равномерный масштаб под формат А1), текст — TNR, длинные строки
подгоняются по ширине бокса.
"""
import json, re, uuid, zipfile, shutil, os
from lxml import etree

ROOT = '/home/user/Kursachpnyavu'
TYP = os.path.join(ROOT, 'google_drive', 'diagram.typ')
VSDX = os.path.join(ROOT, 'google_drive', '6_Диаграмма_классов_А2_ГУИР.550503.001_РР.vsdx')
VSDX_SRC = os.path.join(ROOT, 'gen_pz', 'Рамка_A2_2026_ЭВМ.vsdx')   # шаблон рамки А2 (шрифты и рамки)
KS = 0.85   # масштаб кеглей/строк — как в gen_pz/diagram_layout.py
NSV = 'http://schemas.microsoft.com/office/visio/2012/main'
NS = {'v': NSV}

# ---------- 1. парсер diagram.typ ----------
src = open(TYP, encoding='utf-8').read()

def balanced(s, start):
    depth = 0
    for i in range(start, len(s)):
        if s[i] == '(': depth += 1
        elif s[i] == ')':
            depth -= 1
            if depth == 0:
                return s[start + 1:i]
    raise ValueError('unbalanced')

def to_py(a):
    a = re.sub(r'(\d+\.\d+|\d+)pt', r'\1', a)
    a = a.replace('true', 'True').replace('false', 'False').replace('none', 'None')
    return a

def parse_call(name, s):
    out = []
    for m in re.finditer(r'(?<![A-Za-z_])' + name + r'\(', s):
        body = balanced(s, m.end() - 1)
        try:
            vals = eval('(' + to_py(body) + (',)' if body.strip().endswith(',') else ')'),
                        {'__builtins__': {}}, {})
            out.append(vals)
        except Exception:
            pass  # определение функции #let _name(...)
    return out

m = re.search(r'box\(width: ([\d.]+)pt, height: ([\d.]+)pt', src)
CANVAS = (float(m.group(1)), float(m.group(2)))
CLASSES = parse_call('_class', src)
CORNERS = parse_call('_corner', src)
EDGES = parse_call('_edge', src)
HEADS = parse_call('_head', src)
OPENS = parse_call('_open', src)
print('model: %d classes, %d corners, %d edges, %d heads, %d opens' %
      (len(CLASSES), len(CORNERS), len(EDGES), len(HEADS), len(OPENS)))

# ---------- 2. трансформ координат (pt typst -> inch visio) ----------
# масштаб считается по ХОЛСТУ целиком: отступы макета внутри холста
# становятся полями внутри поля чертежа (блоки не прижимаются к рамке).
X0_PT, Y0_PT = 0.0, 0.0
X1_PT, Y1_PT = CANVAS[0], CANVAS[1]

AREA_X, AREA_Y, AREA_W, AREA_H = 0.79, 0.20, 22.40, 16.14   # поле чертежа А2 (inch)
S = min(AREA_W / ((X1_PT - X0_PT) / 72.0), AREA_H / ((Y1_PT - Y0_PT) / 72.0))
KX = 1.00   # без горизонтального растяжения: холст уже в пропорциях поля
OFF_X = AREA_X + (AREA_W - (X1_PT - X0_PT) * S * KX / 72.0) / 2.0
OFF_Y = AREA_Y + (AREA_H - (Y1_PT - Y0_PT) * S / 72.0) / 2.0
def tx(x_pt):  # typst x (pt, слева) -> visio inch (с растяжением)
    return OFF_X + (x_pt - X0_PT) * S * KX / 72.0
def txu(x_pt):  # то же без растяжения (для пропорций стрелок)
    return OFF_X + (x_pt - X0_PT) * S / 72.0
def ty(y_pt):  # typst y (pt, сверху) -> visio inch (снизу вверх)
    return OFF_Y + (Y1_PT - y_pt) * S / 72.0
print('scale=%.4f kx=%.2f  drawn=%.2f x %.2f in' % (S, KX, (X1_PT - X0_PT) * S * KX / 72, (Y1_PT - Y0_PT) * S / 72))

# ---------- 3. помощники XML ----------
def E(tag, **attrs):
    el = etree.SubElement if False else etree.Element
    return el('{%s}%s' % (NSV, tag), **{k.replace('_', '-'): str(v) for k, v in attrs.items()})

def cell(parent, name, value=None, formula=None, unit=None):
    c = etree.SubElement(parent, '{%s}Cell' % NSV, N=name)
    if value is not None:
        c.set('V', '%.6g' % value if isinstance(value, float) else str(value))
    if formula is not None:
        c.set('F', formula)
    if unit is not None:
        c.set('U', unit)
    return c

def geometry(parent, pts, closed=False, nofill=True, noline=False):
    """pts: список (x,y) в локальных координатах (inch)"""
    g = etree.SubElement(parent, '{%s}Section' % NSV, N='Geometry', IX='0')
    cell(g, 'NoFill', 1 if nofill else 0)
    if noline:
        cell(g, 'NoLine', 1)
    for i, (x, y) in enumerate(pts):
        r = etree.SubElement(g, '{%s}Row' % NSV, T='MoveTo' if i == 0 else 'LineTo', IX=str(i + 1))
        cell(r, 'X', round(x, 6)); cell(r, 'Y', round(y, 6))
    if closed and pts[0] != pts[-1]:
        r = etree.SubElement(g, '{%s}Row' % NSV, T='LineTo', IX=str(len(pts) + 1))
        cell(r, 'X', round(pts[0][0], 6)); cell(r, 'Y', round(pts[0][1], 6))

def char_section(parent, size_pt, style=0, font='Times New Roman'):
    cs = etree.SubElement(parent, '{%s}Section' % NSV, N='Character')
    r = etree.SubElement(cs, '{%s}Row' % NSV, IX='0')
    cell(r, 'Font', 4, formula='FONT("%s")' % font)
    cell(r, 'Color', '#000000')
    cell(r, 'Size', round(size_pt / 72.0, 6), unit='PT')   # V — дюймы, U='PT' — показ
    cell(r, 'Style', style)
    return cs

def para_section(parent, halign):
    ps = etree.SubElement(parent, '{%s}Section' % NSV, N='Paragraph')
    r = etree.SubElement(ps, '{%s}Row' % NSV, IX='0')
    cell(r, 'HorzAlign', halign)
    return ps

def new_shape(parent, pinx, piny, w, h, line_w=0.75, line_pat=1, fill_pat=0, fill_fg=None):
    s = etree.SubElement(parent, '{%s}Shape' % NSV, ID='0', Type='Shape',
                         LineStyle='1', FillStyle='1', TextStyle='1',
                         UniqueID='{%s}' % str(uuid.uuid4()).upper())
    cell(s, 'PinX', round(pinx, 6)); cell(s, 'PinY', round(piny, 6))
    cell(s, 'Width', round(max(w, 1e-6), 6)); cell(s, 'Height', round(max(h, 1e-6), 6))
    cell(s, 'LocPinX', round(max(w, 1e-6) / 2, 6), formula='Width*0.5')
    cell(s, 'LocPinY', round(max(h, 1e-6) / 2, 6), formula='Height*0.5')
    cell(s, 'Angle', 0); cell(s, 'FlipX', 0); cell(s, 'FlipY', 0)
    cell(s, 'LineWeight', line_w / 72.0, unit='PT')   # V — дюймы
    cell(s, 'LinePattern', line_pat)
    cell(s, 'FillPattern', fill_pat)
    if fill_fg:
        cell(s, 'FillForegnd', fill_fg)
    return s

def set_text(shape, text, size_pt, style=0, halign=0):
    cell(shape, 'VerticalAlign', 0)                     # по верху, как строки в typst
    cell(shape, 'LeftMargin', 2.0 / 72.0, unit='PT')
    cell(shape, 'RightMargin', 2.0 / 72.0, unit='PT')
    cell(shape, 'TopMargin', 0.25 / 72.0, unit='PT')
    cell(shape, 'BottomMargin', 0.25 / 72.0, unit='PT')
    char_section(shape, size_pt, style)
    para_section(shape, halign)
    t = etree.SubElement(shape, '{%s}Text' % NSV)
    t.text = text

# ---------- 4. замеры текста (TNR через PIL) для подгонки строк ----------
from PIL import ImageFont
FONTS = {
    (0, 0): '/home/user/Kursachpnyavu/gen_sdacha/fonts/times.ttf',
    (1, 0): '/home/user/Kursachpnyavu/gen_sdacha/fonts/timesbd.ttf',
    (0, 1): '/home/user/Kursachpnyavu/gen_sdacha/fonts/timesi.ttf',
    (1, 1): '/home/user/Kursachpnyavu/gen_sdacha/fonts/timesbi.ttf',
}
_cache = {}
def font_at(pt, bold, italic):
    key = (round(pt * 8), bold, italic)
    if key not in _cache:
        path = FONTS[(1 if bold else 0, 1 if italic else 0)]
        _cache[key] = ImageFont.truetype(path, max(4, int(round(pt * 8))))
    return _cache[key]

def fit_size_pt(text, base_pt, max_w_pt, bold, italic):
    s = base_pt
    while s > 4.0:
        f = font_at(s, bold, italic)
        if f.getlength(text) / 8.0 <= max_w_pt:
            return round(s, 2)
        s -= 0.15
    return round(s, 2)

# ---------- 5. генерация шейпов новой диаграммы ----------
ROW_H = 13.5 * KS   # высота строки (как LINE_H в gen_pz/diagram_layout.py)

def emit_class(parent, c):
    (x, y, w, h, stereo, show_stereo, tmpl, name, isabs, letter,
     hide_attrs, attrs, methods) = c
    w_in, h_in = w * S * KX / 72.0, h * S / 72.0
    px, py = tx(x + w / 2.0), ty(y + h / 2.0)
    # рамка бокса (белая заливка)
    rect = new_shape(parent, px, py, w_in, h_in, fill_pat=1, fill_fg='#FFFFFF')
    geometry(rect, [(0, 0), (w_in, 0), (w_in, h_in), (0, h_in)], closed=True, nofill=False)
    # строки: (local_center_pt, text, size_pt, style, halign, bold_italic)
    rows, dividers = [], []
    yy = 3.0 * KS
    if show_stereo and stereo:
        rows.append((yy + ROW_H / 2, stereo, 8.25 * KS, 0, 1, False, False)); yy += ROW_H
    nm = (letter + '  ' + name) if letter else name
    rows.append((yy + ROW_H / 2, nm, 10.5 * KS, (1 | (2 if isabs else 0)), 1, True, bool(isabs))); yy += ROW_H
    yy += 3.0 * KS
    if not hide_attrs:
        dividers.append(yy); yy += 0.75
        yy += 3.0 * KS
        if not attrs:
            yy += ROW_H
        for (t, st, ab, icon) in attrs:
            rows.append((yy + ROW_H / 2, t, 9.75 * KS, (4 if st else 0) | (2 if ab else 0), 0, bool(st), bool(ab)))
            yy += ROW_H
        yy += 3.0 * KS
    dividers.append(yy); yy += 0.75
    yy += 3.0 * KS
    if not methods:
        yy += ROW_H
    for (t, st, ab, icon) in methods:
        rows.append((yy + ROW_H / 2, t, 9.75 * KS, (4 if st else 0) | (2 if ab else 0), 0, bool(st), bool(ab)))
        yy += ROW_H
    yy += 3.0 * KS
    # центрируем содержимое в боксе по вертикали (остаток от погрешности типст)
    dy = (h - yy) / 2.0
    for i, r in enumerate(rows):
        rows[i] = (r[0] + dy,) + r[1:]
    for i, d in enumerate(dividers):
        dividers[i] = d + dy
    # разделители секций
    for d in dividers:
        ly = ty(y + d)
        ln = new_shape(parent, px, ly, w_in, 1e-6)
        geometry(ln, [(0, 0), (w_in, 0)], closed=False, nofill=True)
        cell(ln, 'LineWeight', 0.75 / 72.0, unit='PT')
    # текстовые строки
    inset_in = 6.0 * KS * S * KX / 72.0
    for (lc, text, size_pt, style, halign, bold, italic) in rows:
        avail_pt = (w - 12.0 * KS) * S * KX - 4.0 * KS       # минус поля текста
        sp = fit_size_pt(text, size_pt * S, avail_pt / 1.03, bold, italic)  # запас 3%
        tw = w_in - 2 * inset_in
        sh = new_shape(parent, px, ty(y + lc), tw, ROW_H * S / 72.0)
        geometry(sh, [(0, 0), (tw, 0)], closed=False, nofill=True, noline=True)
        set_text(sh, text, sp, style, halign)

def emit_corner(parent, cr):
    x, y, w, h, content = cr
    w_in, h_in = w * S / 72.0, h * S / 72.0
    sh = new_shape(parent, tx(x + w / 2), ty(y + h / 2), w_in, h_in,
                   line_pat=2, fill_pat=1, fill_fg='#FFFFFF')
    geometry(sh, [(0, 0), (w_in, 0), (w_in, h_in), (0, h_in)], closed=True, nofill=False)
    set_text(sh, content, 8.25 * KS * S, 0, 1)

def emit_edge(parent, e, dashed):
    pts = [(tx(px), ty(py)) for px, py in e[1:]]
    xs_ = [p[0] for p in pts]; ys_ = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs_), max(xs_), min(ys_), max(ys_)
    w_in, h_in = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
    sh = new_shape(parent, (x0 + x1) / 2, (y0 + y1) / 2, w_in, h_in,
                   line_pat=(2 if dashed else 1))
    geometry(sh, [(px - x0, py - y0) for px, py in pts], closed=False, nofill=True)

def emit_head(parent, hd):
    filled, pts = hd[0], list(hd[1:])   # треугольник (3) или ромб композиции (4)
    dx = tx(pts[0][0]) - txu(pts[0][0])
    vs = [(txu(px) + dx, ty(py)) for px, py in pts]   # пропорции без KX, якорь — на конце ребра
    xs_ = [p[0] for p in vs]; ys_ = [p[1] for p in vs]
    x0, x1, y0, y1 = min(xs_), max(xs_), min(ys_), max(ys_)
    w_in, h_in = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
    sh = new_shape(parent, (x0 + x1) / 2, (y0 + y1) / 2, w_in, h_in,
                   fill_pat=1, fill_fg=('#000000' if filled else '#FFFFFF'))
    geometry(sh, [(px - x0, py - y0) for px, py in vs], closed=True, nofill=False)

def emit_open(parent, op):
    a, tip, b = op
    dx = tx(tip[0]) - txu(tip[0])
    pts = [(txu(px) + dx, ty(py)) for px, py in (a, tip, b)]
    xs_ = [p[0] for p in pts]; ys_ = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs_), max(xs_), min(ys_), max(ys_)
    w_in, h_in = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
    sh = new_shape(parent, (x0 + x1) / 2, (y0 + y1) / 2, w_in, h_in)
    geometry(sh, [(px - x0, py - y0) for px, py in pts], closed=False, nofill=True)

# ---------- 6. сборка page1.xml ----------
z = zipfile.ZipFile(VSDX_SRC)
page = etree.fromstring(z.read('visio/pages/page1.xml'))
shapes_el = page.find('v:Shapes', NS)

def bbox(s):
    def gv(n):
        c = s.find("v:Cell[@N='%s']" % n, NS)
        return float(c.get('V')) if c is not None else 0.0
    px, py, w, h = gv('PinX'), gv('PinY'), gv('Width'), gv('Height')
    return (px - w / 2, py - h / 2, px + w / 2, py + h / 2)

kept, dropped = [], 0
# рамка А2 — весь лист шаблона; в старом файле была группа «Рамка»
has_ramka = any(s.get('NameU') == 'Рамка' for s in shapes_el)
for s in list(shapes_el):
    is_frame = ((s.get('NameU') == 'Рамка') if has_ramka else True)
    if is_frame:
        kept.append(s)
    else:
        shapes_el.remove(s); dropped += 1
print('frame/stamp kept: %d, old diagram dropped: %d' % (len(kept), dropped))



for c in CLASSES:
    emit_class(shapes_el, c)
for cr in CORNERS:
    emit_corner(shapes_el, cr)
for e in EDGES:
    emit_edge(shapes_el, e, e[0] is not None)
for hd in HEADS:
    emit_head(shapes_el, hd)
for op in OPENS:
    emit_open(shapes_el, op)

# ID: сохранённые как есть, новые — с 1000 (уникальные)
nid = 1000
for s in shapes_el.findall('v:Shape', NS):
    if s in kept:
        continue
    s.set('ID', str(nid)); nid += 1

out_xml = etree.tostring(page, xml_declaration=True, encoding='utf-8', standalone=True)
# правки штампа рамки А2: название, тип, шифр, группа (было от шаблона)
for a, b in (('ГУИР.60506110501.YYY ZZ', 'ГУИР.550503.001 РР'),
             ('ЭВМ, гр. XXXXXX', 'ЭВМ, гр. 550503'),
             ('Название пророекта. ', 'Учет автомобилей в таксопарке'),
             ('Тип чертежа', 'Диаграмма классов')):
    n = out_xml.count(a.encode('utf-8'))
    out_xml = out_xml.replace(a.encode('utf-8'), b.encode('utf-8'))
    print('stamp fix %r -> %r: %d' % (a, b, n))
# фамилии в штампе и кегль названия (DOM-точно)
tree2 = etree.fromstring(out_xml)
fam = []
for s2 in tree2.iter('{%s}Shape' % NSV):
    tel = s2.find('v:Text', NS)
    if tel is None:
        continue
    t2 = ''.join(tel.itertext()).strip()
    if t2 == 'Фамилия':
        cm2 = s2.find("v:Cell[@N='PinY']", NS)
        fam.append((float(cm2.get('V')) if cm2 is not None else 0.0, s2))
    elif 'ГУИР' in t2:
        tel.text = 'ГУИР.550503.001 РР'
        for sub in list(tel):
            tel.remove(sub)
        print('stamp designation -> %r' % ''.join(tel.itertext()))
    elif 'ЭВМ' in t2:
        tel.text = 'ЭВМ, гр. 550503'
        for sub in list(tel):
            tel.remove(sub)
        print('stamp group -> %r' % ''.join(tel.itertext()))
    if 'Учет автомобилей' in t2:
        ch2 = s2.find("v:Section[@N='Character']", NS)
        if ch2 is not None:
            for c2 in ch2.find('v:Row', NS).findall('v:Cell', NS):
                if c2.get('N') == 'Size':
                    c2.set('V', '0.1111')   # 8pt: название и тип в поле штампа
                    print('stamp title size -> 0.1111in')
fam.sort(key=lambda t: -t[0])   # верхняя строка (Разраб.) — первая
for (py_, s2), nm_ in zip(fam, ('Шило', 'Ковальчук')):
    tel = s2.find('v:Text', NS)
    tel.text = nm_
    for sub in list(tel):
        tel.remove(sub)
    print('stamp name (PinY=%.2f) -> %r' % (py_, nm_))
out_xml = etree.tostring(tree2, xml_declaration=True, encoding='utf-8', standalone=True)
tmp = VSDX + '.tmp'
zin = zipfile.ZipFile(VSDX_SRC)
zout = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
for item in zin.infolist():
    data = zin.read(item.filename)
    if item.filename == 'visio/pages/page1.xml':
        data = out_xml
    zout.writestr(item, data)
zout.close(); zin.close()
shutil.move(tmp, VSDX)
print('saved', VSDX, os.path.getsize(VSDX))
