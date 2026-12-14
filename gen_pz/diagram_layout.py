#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Перекомпоновка диаграммы классов (diagram.typ -> тот же формат):

- параметры методов с 2+ аргументами заменяются на (...);
- блоки расставлены равномерно, с полями от края листа;
- правый нижний угол оставлен под штамп рамки;
- стрелки ортогональные, минимум изгибов, в коридорах между блоками.
Модель классов берётся из текущего diagram.typ (тот же состав).
"""
import re
import math

ROOT = '/home/user/Kursachpnyavu'
TYP = ROOT + '/google_drive/diagram.typ'
OUT = TYP
PREVIEW = '/tmp/fig_layout_preview.png'

W, H = 1612.80, 1162.08          # поле чертежа рамки А2 (22.40 x 16.14 in)

# ---------------------------------------------------------------- парсер тип
src = open(TYP, encoding='utf-8').read()

def balanced(s, start):
    depth = 0
    for i in range(start, len(s)):
        if s[i] == '(':
            depth += 1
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
            pass
    return out

CLASSES = parse_call('_class', src)
assert len(CLASSES) == 30, len(CLASSES)

# ------------------------------------------------------- сокращение методов
def shorten(sig):
    """+ name(a: T, b: U): R -> + name(...): R при 2+ параметрах."""
    m = re.match(r'^([+\-#~]?\s*[A-Za-z_~:<>=!]+)\s*\((.*)\)(.*)$', sig)
    if not m:
        return sig
    name, params, ret = m.groups()
    params = params.strip()
    if not params:
        return sig
    depth = 0
    commas = 0
    for ch in params:
        if ch in '<(':
            depth += 1
        elif ch in '>)':
            depth -= 1
        elif ch == ',' and depth == 0:
            commas += 1
    if commas >= 1:
        return '%s(...)%s' % (name, ret)
    return sig

def model_of(c):
    (x, y, w, h, stereo, show_stereo, tmpl, name, isabs, letter,
     hide_attrs, attrs, methods) = c
    attrs2 = [(shorten(t), st, ab, ic) for (t, st, ab, ic) in attrs]
    methods2 = [(shorten(t), st, ab, ic) for (t, st, ab, ic) in methods]
    return dict(x=x, y=y, w=w, h=h, name=name, stereo=stereo, show=show_stereo,
                isabs=isabs, letter=letter, hide_attrs=hide_attrs,
                attrs=attrs2, methods=methods2)

MODELS = [model_of(c) for c in CLASSES]
BY_NAME = {m['name']: m for m in MODELS}
REAL = [m for m in MODELS if m['name'] != 'T']     # угловые метки не трогаем
NAMES = [m['name'] for m in REAL]

# ------------------------------------------------------------- размеры боксов
# KS — масштаб кеглей/строк: 30 боксов должны помещаться в поле А2
KS = 0.85
LINE_H = 13.5 * KS
PAD_Y = 3.0 * KS

def text_w(s, pt):
    return len(s) * pt * 0.47

def box_size(m):
    rows = []
    if m['show'] and m['stereo']:
        rows.append((m['stereo'], 8.25 * KS))
    rows.append((m['name'], 10.5 * KS))
    n_head = len(rows)
    rows += [(t, 9.75 * KS) for (t, _, _, _) in m['attrs']]
    rows += [(t, 9.75 * KS) for (t, _, _, _) in m['methods']]
    wid = max(text_w(t, pt) for (t, pt) in rows) + 24.0 * KS
    wid = max(wid, 150.0 * KS)
    n_div = 1 if not m['hide_attrs'] else 0
    n_div += 1
    h = PAD_Y * 2 + LINE_H * n_head + 0.75 * n_div + LINE_H * (len(rows) - n_head) + PAD_Y
    if not m['hide_attrs'] and not m['attrs']:
        h += LINE_H
    if not m['methods']:
        h += LINE_H
    return wid, h

SIZES = {m['name']: box_size(m) for m in REAL}

# ------------------------------------------------------------------- макет
# холст = поле чертежа А2 (x вправо, y вниз).
# служебные зоны рамки: угловая надпись «ГУИР…» (верх-лево) и штамп (низ-право).
MARGIN = 20.0
DESC_X, DESC_Y = 450.0, 220.0     # угловая надпись: x < DESC_X и y < DESC_Y
STAMP_X, STAMP_Y = 1078.0, 990.0  # штамп: x > STAMP_X и y > STAMP_Y

POS = {}

def place(name, cx, cy):
    POS[name] = (float(cx), float(cy))

# левый столбец: исключения + аккумулятор (ниже угловой надписи)
place('MyException', 135, 300)
place('Exc_file', 135, 415)
place('Exc_input', 135, 505)
place('Exc_container', 135, 595)
place('Exc_undo', 135, 685)
place('anonymous_namespace{TaxiPark.cpp}::Accumulator', 135, 870)
place('Algorithm', 140, 1040)
# центр-лево: иерархия транспорта + подклассы
place('Vehicle', 560, 150)
place('Car', 560, 415)
place('TaxiCar', 560, 820)
place('MinivanTaxi', 340, 850)
place('SedanTaxi', 340, 1035)
place('ElectricTaxi', 830, 850)
# центр: парк
place('TaxiPark', 930, 330)
place('CarItem', 930, 645)
place('Trip', 1165, 620)
place('Date', 1180, 825)
place('std::formatter<Date>', 1035, 915)
place('FileStore', 890, 1040)
# вложенные классы парка
place('TaxiPark::Stats', 1159, 300)
place('TaxiPark::UndoAction', 1159, 460)
# правый столбец: контейнер
place('Container', 1342, 300)
place('Container::Node', 1342, 530)
place('Iterator', 1342, 680)
# правый край: записи файлов (выше штампа)
place('RawRecord', 1525, 185)
place('RawTrip', 1525, 400)
place('TripHeader', 1525, 520)
place('FileHeader', 1525, 640)
place('IndexHeader', 1525, 760)
place('IndexEntry', 1525, 880)

assert set(POS) == set(NAMES), set(NAMES) ^ set(POS)

def box_rect(n):
    cx, cy = POS[n]
    w, h = SIZES[n]
    return cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2

def overlaps(a, b):
    ax0, ay0, ax1, ay1 = box_rect(a)
    bx0, by0, bx1, by1 = box_rect(b)
    return ax1 > bx0 + 4 and bx1 > ax0 + 4 and ay1 > by0 + 4 and by1 > ay0 + 4

for i in range(len(NAMES)):
    for j in range(i + 1, len(NAMES)):
        assert not overlaps(NAMES[i], NAMES[j]), ('overlap', NAMES[i], NAMES[j])
for n in NAMES:
    x0, y0, x1, y1 = box_rect(n)
    assert x0 > MARGIN and x1 < W - MARGIN and y0 > MARGIN and y1 < H - MARGIN, ('bounds', n)
    assert not (x1 > STAMP_X and y1 > STAMP_Y), ('stamp zone', n)
    assert not (x0 < DESC_X and y0 < DESC_Y), ('desc zone', n)
print('layout ok: %d boxes' % len(NAMES))

# ----------------------------------------------------------------- рёбра
EDGES = [
    # (src, dst, kind): inherit | compose | assoc | dep
    ('Car', 'Vehicle', 'inherit'),
    ('TaxiCar', 'Car', 'inherit'),
    ('SedanTaxi', 'TaxiCar', 'inherit'),
    ('MinivanTaxi', 'TaxiCar', 'inherit'),
    ('ElectricTaxi', 'TaxiCar', 'inherit'),
    ('Exc_file', 'MyException', 'inherit'),
    ('Exc_input', 'MyException', 'inherit'),
    ('Exc_container', 'MyException', 'inherit'),
    ('Exc_undo', 'MyException', 'inherit'),
    ('CarItem', 'TaxiCar', 'compose'),
    ('TaxiPark', 'Container', 'compose'),
    ('TaxiPark', 'CarItem', 'compose'),
    ('TaxiPark', 'TaxiPark::UndoAction', 'compose'),
    ('TaxiPark::UndoAction', 'CarItem', 'compose'),
    ('TaxiPark', 'Trip', 'compose'),
    ('TaxiPark', 'TaxiPark::Stats', 'dep'),
    ('Container', 'Container::Node', 'compose'),
    ('Trip', 'Date', 'compose'),
    ('TaxiCar', 'Date', 'compose'),
    ('Container::Node', 'Container::Node', 'assoc'),
    ('Iterator', 'Container::Node', 'assoc'),
    ('Container', 'Iterator', 'dep'),
    ('FileStore', 'TaxiPark', 'dep'),
    ('TaxiCar', 'RawRecord', 'dep'),
    ('TaxiPark', 'Date', 'dep'),
    ('std::formatter<Date>', 'Date', 'dep'),
]

def seg_box_hits(p, q, skip):
    (x1, y1), (x2, y2) = p, q
    lo_x, hi_x = min(x1, x2), max(x1, x2)
    lo_y, hi_y = min(y1, y2), max(y1, y2)
    for n in NAMES:
        if n in skip:
            continue
        bx0, by0, bx1, by1 = box_rect(n)
        if lo_x == hi_x:      # вертикаль
            if bx0 + 1 < lo_x < bx1 - 1 and hi_y > by0 + 1 and lo_y < by1 - 1:
                return True
        elif lo_y == hi_y:    # горизонталь
            if by0 + 1 < lo_y < by1 - 1 and hi_x > bx0 + 1 and lo_x < bx1 - 1:
                return True
    return False

def seg_border_penalty(p, q):
    """штраф за трассу, идущую вдоль границы бокса."""
    (x1, y1), (x2, y2) = p, q
    lo_x, hi_x = min(x1, x2), max(x1, x2)
    lo_y, hi_y = min(y1, y2), max(y1, y2)
    pen = 0
    for n in NAMES:
        bx0, by0, bx1, by1 = box_rect(n)
        if lo_x == hi_x:
            if min(abs(lo_x - bx0), abs(lo_x - bx1)) < 3.0:
                ov = min(hi_y, by1) - max(lo_y, by0)
                if ov > 12:
                    pen += 700
        elif lo_y == hi_y:
            if min(abs(lo_y - by0), abs(lo_y - by1)) < 3.0:
                ov = min(hi_x, bx1) - max(lo_x, bx0)
                if ov > 12:
                    pen += 700
    return pen

def path_hits(pts, skip):
    return any(seg_box_hits(pts[i], pts[i + 1], skip) for i in range(len(pts) - 1))

def cleanup(pts):
    out = [pts[0]]
    for p in pts[1:]:
        if p != out[-1]:
            out.append(p)
    res = [out[0]]
    for i in range(1, len(out) - 1):
        ax, ay = res[-1]
        bx, by = out[i]
        cx, cy = out[i + 1]
        if (ax == bx == cx) or (ay == by == cy):
            continue
        res.append(out[i])
    res.append(out[-1])
    return res

def side_points(rect, side, slots=3):
    x0, y0, x1, y1 = rect
    out = []
    for k in range(slots):
        f = 0.5 + (k - (slots - 1) / 2) * 0.35
        f = min(0.85, max(0.15, f))
        if side == 'T':
            out.append((x0 + (x1 - x0) * f, y0))
        elif side == 'B':
            out.append((x0 + (x1 - x0) * f, y1))
        elif side == 'L':
            out.append((x0, y0 + (y1 - y0) * f))
        else:
            out.append((x1, y0 + (y1 - y0) * f))
    return out

NORMAL = {'T': (0, -1), 'B': (0, 1), 'L': (-1, 0), 'R': (1, 0)}

def route(a, b):
    skip = set()   # даже собственные боксы нельзя пересекать (кроме якорей)
    ra, rb = box_rect(a), box_rect(b)
    if a == b:
        x1 = ra[2]
        cy = (ra[1] + ra[3]) / 2
        cx = (ra[0] + ra[2]) / 2
        return [(x1, cy), (x1 + 50, cy), (x1 + 50, ra[1] - 35),
                (cx, ra[1] - 35), (cx, ra[1])]
    ST = 16.0   # отступ от кромки: вход/выход строго по нормали
    cands = []
    for sa in 'TBRL':
        na = NORMAL[sa]
        for sb in 'TBRL':
            nb_ = NORMAL[sb]
            for pa in side_points(ra, sa):
                for pb in side_points(rb, sb):
                    ja = (pa[0] + na[0] * ST, pa[1] + na[1] * ST)
                    jb = (pb[0] + nb_[0] * ST, pb[1] + nb_[1] * ST)
                    mids = [[ja, jb],
                            [ja, (jb[0], ja[1]), jb],
                            [ja, (ja[0], jb[1]), jb]]
                    my_ = (ja[1] + jb[1]) / 2
                    mx_ = (ja[0] + jb[0]) / 2
                    for d in (-75, -45, -25, -14, 14, 25, 45, 75):
                        mids.append([ja, (ja[0], my_ + d), (jb[0], my_ + d), jb])
                        mids.append([ja, (mx_ + d, ja[1]), (mx_ + d, jb[1]), jb])
                    for lane in (2620, 2330, 2120, 1960, 1810, 1620, 1400, 1210,
                                 1080, 1030, 750, 527, 380, 342, 115):
                        mids.append([ja, (lane, ja[1]), (lane, jb[1]), jb])
                        mids.append([ja, (ja[0], lane), (jb[0], lane), jb])
                    for m_ in mids:
                        cands.append([pa] + m_ + [pb])
    best, best_score = None, None
    for c in cands:
        c = cleanup(c)
        if any(c[i][0] != c[i + 1][0] and c[i][1] != c[i + 1][1]
               for i in range(len(c) - 1)):
            continue
        if path_hits(c, skip):
            continue
        bends = len(c) - 2
        length = sum(abs(c[i + 1][0] - c[i][0]) + abs(c[i + 1][1] - c[i][1])
                     for i in range(len(c) - 1))
        pen = sum(seg_border_penalty(c[i], c[i + 1]) for i in range(len(c) - 1))
        score = bends * 500 + length + pen
        if best_score is None or score < best_score:
            best, best_score = c, score
    if best is None:
        # запасной вариант: короткий отрезок вдоль нормали до пересечения
        pa = side_points(ra, 'R')[1]
        pb = side_points(rb, 'L')[1]
        best = cleanup([pa, (pb[0], pa[1]), pb])
        if path_hits(best, skip):
            best = cleanup([pa, (pa[0], pb[1]), pb])
    return best

# параллельное смещение совпадающих трасс (только внутренние точки)
USED = {}

def shift_if_used(pts, idx):
    def key(p, q):
        return (round(p[0], 1), round(p[1], 1), round(q[0], 1), round(q[1], 1))
    k = key(pts[0], pts[-1])
    n = USED.get(k, 0)
    USED[k] = n + 1
    if n == 0 or len(pts) < 3:
        return pts
    d = 9.0 * n * (1 if idx % 2 == 0 else -1)
    out = [pts[0]]
    for (x, y) in pts[1:-1]:
        out.append((x + d if x == pts[0][0] == pts[-1][0] else x,
                    y + d if y == pts[0][1] == pts[-1][1] else y))
    out.append(pts[-1])
    return cleanup(out)

ROUTES = {}
for i, (a, b, kind) in enumerate(EDGES):
    ROUTES[(a, b, kind)] = shift_if_used(route(a, b), i)

nb = sum(len(p) - 2 for p in ROUTES.values())
assert nb <= len(EDGES) * 2, ('too many bends', nb)
print('routed %d edges, total bends: %d' % (len(EDGES), nb))

# ------------------------------------------------------- запись diagram.typ
def pt(v):
    return '%.2fpt' % v

def fmt_member(m):
    t, st, ab, _ic = m
    return '("%s", %s, %s, none)' % (t.replace('"', '\\"'),
                                     'true' if st else 'false',
                                     'true' if ab else 'false')

lines = []
lines.append('// Generated by Diagramator from style "GOST" — do not edit, it is overwritten on save.')
lines.append('// Usage: #import "diagram.typ": diagram')
lines.append('//        #diagram()  or  #diagram(scale: 80%)')
lines.append('')
header = src[:src.index('  let body = box(')]
# метрики typ-шаблона масштабируем под KS (кегли/высоты строк)
for v in ('13.50', '6.00', '5.40', '7.80', '8.25', '10.50', '9.75'):
    header = header.replace('%spt' % v, '%.2fpt' % (round(float(v) * KS, 2)))
body_def = 'box(width: %.2fpt, height: %.2fpt' % (W, H)
lines.append(header.rstrip())
lines.append('  let body = %s, {' % body_def)

for m in MODELS:
    if m['name'] == 'T':
        x, y, w, h = m['x'], m['y'], m['w'], m['h']
    else:
        w, h = SIZES[m['name']]
        cx, cy = POS[m['name']]
        x, y = cx - w / 2, cy - h / 2
    attrs = ', '.join(fmt_member(a) for a in m['attrs'])
    methods = ', '.join(fmt_member(a) for a in m['methods'])
    lines.append('    _class(%s, %s, %s, %s, %s, true, none, "%s", %s, %s, %s, (%s%s), (%s%s))' % (
        pt(x), pt(y), pt(w), pt(h),
        'none' if not m['stereo'] else '"%s"' % m['stereo'],
        m['name'],
        'true' if m['isabs'] else 'false',
        'none' if not m['letter'] else '"%s"' % m['letter'],
        'true' if m['hide_attrs'] else 'false',
        attrs, ',' if m['attrs'] else '',
        methods, ',' if m['methods'] else ''))

# подписи «T» (параметр шаблона) — на рёбрах к Container::Node, как в оригинале:
# подпись висит под (или слева от) самой длинной полосы трассы
for key in (('Container', 'Container::Node', 'compose'),
            ('Iterator', 'Container::Node', 'assoc')):
    pts = ROUTES[key]
    bi, bL = 0, -1.0
    for i in range(len(pts) - 1):
        L = abs(pts[i + 1][0] - pts[i][0]) + abs(pts[i + 1][1] - pts[i][1])
        if L > bL:
            bi, bL = i, L
    (x1, y1), (x2, y2) = pts[bi], pts[bi + 1]
    lw, lh = 67.5 * KS, 24.0 * KS
    if y1 == y2:      # горизонтальная полоса: подпись под линией
        lines.append('    _corner(%s, %s, %s, %s, "T")' % (
            pt((x1 + x2) / 2 - lw / 2), pt(y1 - 3.0), pt(lw), pt(lh)))
    else:             # вертикальная полоса: подпись слева от линии
        lines.append('    _corner(%s, %s, %s, %s, "T")' % (
            pt(x1 - 3.0 - lw), pt((y1 + y2) / 2 - lh / 2), pt(lw), pt(lh)))

def arrow_heads(pts, kind):
    out = []
    def unit(a, b):
        dx, dy = a[0] - b[0], a[1] - b[1]
        L = math.hypot(dx, dy) or 1
        return dx / L, dy / L
    if kind == 'inherit':
        tip, back = pts[-1], pts[-2]
        ux, uy = unit(tip, back)
        px, py = -uy, ux
        s = 12.0
        out.append('    _head(false, (%s, %s), (%s, %s), (%s, %s))' % (
            pt(tip[0]), pt(tip[1]),
            pt(tip[0] - ux * s + px * s * 0.55), pt(tip[1] - uy * s + py * s * 0.55),
            pt(tip[0] - ux * s - px * s * 0.55), pt(tip[1] - uy * s - py * s * 0.55)))
    if kind == 'compose':
        tip, back = pts[0], pts[1]
        ux, uy = unit(tip, back)
        px, py = -uy, ux
        # ромб композиции: 16.2 x 7.2 pt (пропорции исходной диаграммы), без лишнего веса
        L, Wd = 16.2, 7.2
        out.append('    _head(true, (%s, %s), (%s, %s), (%s, %s), (%s, %s))' % (
            pt(tip[0]), pt(tip[1]),
            pt(tip[0] - ux * L / 2 + px * Wd / 2), pt(tip[1] - uy * L / 2 + py * Wd / 2),
            pt(tip[0] - ux * L), pt(tip[1] - uy * L),
            pt(tip[0] - ux * L / 2 - px * Wd / 2), pt(tip[1] - uy * L / 2 - py * Wd / 2)))
    if kind in ('assoc', 'dep', 'compose'):
        tip, back = pts[-1], pts[-2]
        ux, uy = unit(tip, back)
        px, py = -uy, ux
        s = 10.0
        out.append('    _open((%s, %s), (%s, %s), (%s, %s))' % (
            pt(tip[0] - ux * s + px * s * 0.55), pt(tip[1] - uy * s + py * s * 0.55),
            pt(tip[0]), pt(tip[1]),
            pt(tip[0] - ux * s - px * s * 0.55), pt(tip[1] - uy * s - py * s * 0.55)))
    return out

for (a, b, kind), pts in ROUTES.items():
    dash = '(4.50pt, 3.00pt)' if kind == 'dep' else 'none'
    ptxt = ', '.join('(%s, %s)' % (pt(x), pt(y)) for (x, y) in pts)
    lines.append('    _edge(%s, %s)' % (dash, ptxt))
    lines.extend(arrow_heads(pts, kind))

lines.append('  })')
lines.append('  if scale == 100% { body } else { std.scale(scale, reflow: true, body) }')
lines.append('}')
open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('written', OUT)

# --------------------------------------------------------------- предпросмотр
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

fig, ax = plt.subplots(figsize=(19, 15.5))
ax.set_xlim(0, W)
ax.set_ylim(H, 0)
for m in REAL:
    w, h = SIZES[m['name']]
    x, y = POS[m['name']]
    x -= w / 2
    y -= h / 2
    ax.add_patch(Rectangle((x, y), w, h, fill=False, lw=0.8))
    yy = y + 12
    ax.text(x + w / 2, yy, m['name'], ha='center', va='center', fontsize=7, weight='bold')
    ax.plot([x, x + w], [y + 18, y + 18], lw=0.5)
    yy += 12
    for (t, _, _, _) in m['attrs'][:40]:
        ax.text(x + 4, yy + 6, t[:72], fontsize=4.2, va='center')
        yy += 11
    ax.plot([x, x + w], [yy + 4, yy + 4], lw=0.5)
    yy += 10
    for (t, _, _, _) in m['methods'][:60]:
        ax.text(x + 4, yy + 5, t[:72], fontsize=4.2, va='center')
        yy += 11
for (a, b, kind), pts in ROUTES.items():
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, lw=0.7, ls='--' if kind == 'dep' else '-', color='black')
ax.add_patch(Rectangle((STAMP_X, STAMP_Y), W - STAMP_X, H - STAMP_Y, fill=True,
                       color='#ffdddd', alpha=0.6))
fig.savefig(PREVIEW, dpi=110, bbox_inches='tight')
print('preview ->', PREVIEW)
