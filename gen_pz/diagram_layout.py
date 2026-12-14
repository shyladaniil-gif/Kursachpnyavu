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

W, H = 3401.0, 2196.40           # холст в пропорциях поля чертежа А1 (32.13x20.75 in)
OLD_W = 2617.91                   # координаты макета заданы в старой системе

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
LINE_H = 13.5
PAD_Y = 3.0

def text_w(s, pt):
    return len(s) * pt * 0.47

def box_size(m):
    rows = []
    if m['show'] and m['stereo']:
        rows.append((m['stereo'], 8.25))
    rows.append((m['name'], 10.5))
    n_head = len(rows)
    rows += [(t, 9.75) for (t, _, _, _) in m['attrs']]
    rows += [(t, 9.75) for (t, _, _, _) in m['methods']]
    wid = max(text_w(t, pt) for (t, pt) in rows) + 24.0
    wid = max(wid, 150.0)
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
# y сверху вниз; поля от края холста; правый нижний угол — под штамп.
TOP, BOT, LEFT, RIGHT = 130.0, 140.0, 110.0, 110.0
STAMP_X, STAMP_Y = 0.70 * W, 0.82 * H

POS = {}
XK = (W - 220.0) / (OLD_W - 220.0)   # равномерное растяжение сетки по X

def place(name, cx, cy):
    POS[name] = (110.0 + (cx - 110.0) * XK, cy)

# левый верх: исключения (родитель сверху, наследники колонкой ниже)
place('MyException', 230, 220)
place('Exc_file', 230, 440)
place('Exc_input', 230, 570)
place('Exc_container', 230, 700)
place('Exc_undo', 230, 820)
# центр: иерархия транспорта
place('Vehicle', 900, 300)
place('Car', 900, 620)
place('TaxiCar', 900, 1120)
place('SedanTaxi', 560, 1560)
place('MinivanTaxi', 900, 1560)
place('ElectricTaxi', 1240, 1560)
# правый центр: парк
place('TaxiPark', 1620, 380)
place('Algorithm', 2050, 380)
place('Container', 1620, 830)
place('Container::Node', 1620, 1140)
place('Iterator', 1620, 1400)
place('CarItem', 1400, 1330)
place('TaxiPark::Stats', 1900, 1250)
place('TaxiPark::UndoAction', 1900, 1500)
place('anonymous_namespace{TaxiPark.cpp}::Accumulator', 2080, 1630)
# низ-центр: даты/поездки
place('Date', 900, 1830)
place('Trip', 1180, 1830)
place('std::formatter<Date>', 1560, 1830)
# правый край: хранилище
place('FileStore', 2150, 780)
place('RawRecord', 2430, 1010)
place('RawTrip', 2430, 1330)
place('FileHeader', 2430, 1550)
place('TripHeader', 2280, 1550)
place('IndexHeader', 2280, 1730)
place('IndexEntry', 2430, 1730)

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
    assert x0 > LEFT and x1 < W - RIGHT and y0 > TOP and y1 < H - BOT, ('bounds', n)
    assert not (x1 > STAMP_X and y1 > STAMP_Y), ('stamp zone', n)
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
    cands = []
    for sa in 'TBRL':
        na = NORMAL[sa]
        for sb in 'TBRL':
            nb_ = NORMAL[sb]
            for pa in side_points(ra, sa):
                for pb in side_points(rb, sb):
                    if pa[0] == pb[0] or pa[1] == pb[1]:
                        cands.append([pa, pb])
                    cands.append([pa, (pb[0], pa[1]), pb])
                    cands.append([pa, (pa[0], pb[1]), pb])
                    # U-образный обход с отступом от границ
                    ja = (pa[0] + na[0] * 16, pa[1] + na[1] * 16)
                    jb = (pb[0] + nb_[0] * 16, pb[1] + nb_[1] * 16)
                    cands.append([pa, ja, (ja[0], jb[1]), jb, pb])
                    # Z через динамические коридоры
                    my_ = (pa[1] + pb[1]) / 2
                    mx_ = (pa[0] + pb[0]) / 2
                    for d in (-75, -45, -25, -14, 14, 25, 45, 75):
                        cands.append([pa, (pa[0], my_ + d), (pb[0], my_ + d), pb])
                        cands.append([pa, (mx_ + d, pa[1]), (mx_ + d, pb[1]), pb])
                    for lane in (2620, 2330, 2120, 1960, 1810, 1620, 1400, 1210,
                                 1080, 1030, 750, 527, 380, 342, 115):
                        cands.append([pa, (lane, pa[1]), (lane, pb[1]), pb])
                        cands.append([pa, (pa[0], lane), (pb[0], lane), pb])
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

# угловые метки (как в исходном файле)
lines.append('    _corner(944.80pt, 30.16pt, 67.50pt, 24.00pt, "T")')
lines.append('    _corner(166.08pt, 310.29pt, 67.50pt, 24.00pt, "T")')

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
        s = 11.0
        out.append('    _head(true, (%s, %s), (%s, %s), (%s, %s), (%s, %s))' % (
            pt(tip[0]), pt(tip[1]),
            pt(tip[0] - ux * s + px * s), pt(tip[1] - uy * s + py * s),
            pt(tip[0] - ux * s * 2), pt(tip[1] - uy * s * 2),
            pt(tip[0] - ux * s - px * s), pt(tip[1] - uy * s - py * s)))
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
