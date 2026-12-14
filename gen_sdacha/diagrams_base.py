# -*- coding: utf-8 -*-
"""Чертежи как в образце СДАЧА: схемы — А4 портрет, 2 листа (ГОСТ 19.701 тип Б);
   диаграмма классов — А1. Штампы ЕСПД 185x55 (л.1) и 185x15 (л.2)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon
import matplotlib.font_manager as fm

MPF = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
_FDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
F = fm.FontProperties(fname=os.path.join(_FDIR, "gostb.ttf"))
FI = fm.FontProperties(fname=os.path.join(_FDIR, "gostb.ttf"))
FIB = fm.FontProperties(fname=os.path.join(_FDIR, "gostb.ttf"))
FS = 8.6          # основной текст символов (курсив, ~2.5 мм прописные)
FSL = 7.6         # мелкий
FST = 6.0         # штамп

LW = 0.9          # линии символов
LWF = 1.2         # рамка

SIGN1 = "Шило"
SIGN2 = "Ковальчук"


def frame4(ax):
    """Рамка А4: левое поле 20, остальные 5."""
    ax.add_patch(Rectangle((5, 5), 200, 287, fill=False, lw=LWF))
    ax.add_patch(Rectangle((20, 10), 180, 277, fill=False, lw=0.7))


def stamp_full(ax, code, name1, name2, sheet, sheets):
    """Основная надпись 185x55 внизу (вариант а рис. 3.1 СТП / образец)."""
    x0, y0 = 20, 5
    ax.add_patch(Rectangle((x0, y0), 185, 55, fill=False, lw=LWF))
    def line(x1, y1, x2, y2, lw=0.5):
        ax.plot([x1, x2], [y1, y2], lw=lw, color="black")
    def txt(x, y, s, size=FST, bold=False, ha="left", va="center"):
        ax.text(x, y, s, fontproperties=FIB if bold else FI, fontsize=size,
                ha=ha, va=va, linespacing=1.25)
    for xx in (27, 37, 60, 75, 85, 155):
        line(xx, y0, xx, y0 + 55)
    for yy in (15, 20, 25, 30, 35, 40, 45, 50):
        line(x0, y0 + yy, x0 + 65, y0 + yy)
    # шапка слева (строка 35..40)
    txt(21, y0 + 37.5, "Изм.", 5); txt(28, y0 + 37.5, "Лист", 5)
    txt(38, y0 + 37.5, "№ докум.", 5); txt(61, y0 + 37.5, "Подп.", 5)
    txt(76, y0 + 37.5, "Дата", 5)
    rows = [("Разраб.", SIGN1, 32.5), ("Пров.", SIGN2, 27.5),
            ("Т. контр.", "", 22.5), ("Н. контр.", "", 12.5), ("Утв.", "", 7.5)]
    for a, b, yy in rows:
        txt(21, y0 + yy, a, 5)
        if b:
            txt(38, y0 + yy, b, 5)
    # средний блок
    line(85, y0 + 40, 155, y0 + 40)
    txt(120, y0 + 47.5, code, 9, bold=True, ha="center")
    txt(120, y0 + 28, name1, 8, ha="center")
    txt(120, y0 + 18, name2, 8, ha="center")
    # правый блок
    line(155, y0 + 35, 205, y0 + 35)
    line(155, y0 + 30, 205, y0 + 30)
    line(155, y0 + 15, 205, y0 + 15)
    line(163, y0 + 35, 163, y0 + 55)
    line(182, y0 + 35, 182, y0 + 55)
    line(167, y0 + 15, 167, y0 + 35)
    line(185, y0 + 15, 185, y0 + 35)
    txt(156, y0 + 47.5, "Лит.", 5)
    txt(164, y0 + 47.5, "Масса", 5)
    txt(183, y0 + 47.5, "Масштаб", 5)
    txt(157, y0 + 32.5, "Т", 6, bold=True)
    txt(156, y0 + 22.5, "Лист", 5)
    txt(168, y0 + 22.5, "Листов", 5)
    txt(161, y0 + 22.5, str(sheet), 6, bold=True)
    txt(176, y0 + 22.5, str(sheets), 6, bold=True)
    txt(156, y0 + 7.5, "ЭВМ, гр. 550503", 5)


def stamp_short(ax, code, sheet):
    """Надпись последующего листа 185x15."""
    x0, y0 = 20, 5
    ax.add_patch(Rectangle((x0, y0), 185, 15, fill=False, lw=LWF))
    def line(x1, y1, x2, y2):
        ax.plot([x1, x2], [y1, y2], lw=0.5, color="black")
    def txt(x, y, s, size=FST, bold=False, ha="left", va="center"):
        ax.text(x, y, s, fontproperties=FIB if bold else FI, fontsize=size, ha=ha, va=va)
    for xx in (27, 37, 60, 75):
        line(xx, y0, xx, y0 + 15)
    line(x0, y0 + 10, 85, y0 + 10)
    line(85, y0, 85, y0 + 15)
    line(155, y0, 155, y0 + 15)
    line(185, y0, 185, y0 + 15)
    line(155, y0 + 7, 205, y0 + 7)
    txt(28, y0 + 12.5, "Изм.", 5); txt(38, y0 + 12.5, "Лист", 5)
    txt(41, y0 + 12.5, "№ докум.", 5); txt(62, y0 + 12.5, "Подп.", 5)
    txt(76, y0 + 12.5, "Дата", 5)
    txt(120, y0 + 7.5, code, 9, bold=True, ha="center")
    txt(156, y0 + 11, "Лист", 5)
    txt(172, y0 + 3.5, str(sheet), 6, bold=True)


def note_box(ax, x, y, lines, w=34):
    """Выноска-комментарий (пунктирная линия от терминатора)."""
    n = len(lines)
    h = 5 * n + 3
    ax.plot([x - 2, x + 2], [y, y], lw=0.7, ls=(0, (3, 2)))
    ax.add_patch(Rectangle((x + 2, y - h / 2), w, h, fill=False, lw=0.6,
                           linestyle=(0, (3, 2))))
    ax.text(x + 4, y, "\n".join(lines), fontproperties=FI, fontsize=FSL,
            ha="left", va="center", linespacing=1.3)


# ------------------------------------------------------------- символы

def sym(ax, kind, cx, cy, w, h, s, fs=FS):
    if kind == "term":
        ax.add_patch(FancyBboxPatch((cx - w / 2 + h / 2, cy - h / 2), w - h, h,
                                    boxstyle=f"round,pad={h/2}", fill=False, lw=LW))
    elif kind == "proc":
        ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fill=False, lw=LW))
    elif kind == "pre":
        ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fill=False, lw=LW))
        ax.plot([cx - w / 2 + 3, cx - w / 2 + 3], [cy - h / 2, cy + h / 2], lw=LW)
        ax.plot([cx + w / 2 - 3, cx + w / 2 - 3], [cy - h / 2, cy + h / 2], lw=LW)
    elif kind == "io":
        sk = h * 0.45
        ax.add_patch(Polygon([(cx - w / 2 + sk, cy - h / 2), (cx + w / 2, cy - h / 2),
                              (cx + w / 2 - sk, cy + h / 2), (cx - w / 2, cy + h / 2)],
                             fill=False, lw=LW))
    elif kind == "dec":
        ax.add_patch(Polygon([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2),
                              (cx - w / 2, cy)], fill=False, lw=LW))
    elif kind == "conn":
        ax.add_patch(plt.Circle((cx, cy), h / 2, fill=False, lw=LW))
        ax.text(cx, cy, s, fontproperties=FIB, fontsize=FS, ha="center", va="center")
        return
    ax.text(cx, cy, s, fontproperties=FI, fontsize=fs, ha="center", va="center",
            linespacing=1.3)


def arr(ax, x1, y1, x2, y2, lab=None, lx=0, ly=0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=0.7, shrinkA=0, shrinkB=0,
                                mutation_scale=7))
    if lab:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, lab, fontproperties=FIB,
                fontsize=FSL, ha="center", va="center")


def branch(ax, x, y, dir, lab):
    """Слияние: точка + подпись Да/Нет."""
    ax.plot([x], [y], marker="o", ms=2, color="black")


def conn_bracket(ax, x, y, text, dx=2):
    """Выноска соединителя: -| - К листу N."""
    ax.plot([x, x + dx, x + dx, x + dx + 2], [y, y, y + 2.2, y + 2.2], lw=0.7)
    ax.text(x + dx + 3, y + 2.2, text, fontproperties=FI, fontsize=FSL,
            ha="left", va="center")


def new_page(path_png, path_pdf, code, name1, name2, sheet, sheets, wide=False):
    if wide:   # А1 landscape
        W, H = 841, 594
        fig = plt.figure(figsize=(W / 25.4, H / 25.4))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
        ax.add_patch(Rectangle((20, 5), 816, 584, fill=False, lw=LWF))
        ax.add_patch(Rectangle((35, 10), 791, 574, fill=False, lw=0.7))
        x0, y0 = 636, 5
        # штамп А1 — та же сетка 185x55 (сдвинута вправо)
        _stamp_at(ax, x0, y0, code, name1, name2, sheet, sheets)
    else:
        fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis("off")
        frame4(ax)
        if sheets == 1 or sheet == 1:
            stamp_full(ax, code, name1, name2, sheet, sheets)
        else:
            stamp_short(ax, code, sheet)
    return fig, ax


def _stamp_at(ax, x0, y0, code, name1, name2, sheet, sheets):
    """Универсальный штамп 185x55 в позиции (x0,y0)."""
    def line(x1, y1, x2, y2, lw=0.5):
        ax.plot([x1, x2], [y1, y2], lw=lw, color="black")
    def txt(x, y, s, size=FST, bold=False, ha="left", va="center"):
        ax.text(x, y, s, fontproperties=FIB if bold else FI, fontsize=size,
                ha=ha, va=va, linespacing=1.25)
    ax.add_patch(Rectangle((x0, y0), 185, 55, fill=False, lw=LWF))
    for xx in (7, 17, 40, 55, 65, 135):
        line(x0 + xx, y0, x0 + xx, y0 + 55)
    for yy in (15, 20, 25, 30, 35, 40, 45, 50):
        line(x0, y0 + yy, x0 + 65, y0 + yy)
    txt(x0 + 8, y0 + 37.5, "Изм.", 5); txt(x0 + 18, y0 + 37.5, "Лист", 5)
    txt(x0 + 21, y0 + 37.5, "№ докум.", 5); txt(x0 + 42, y0 + 37.5, "Подп.", 5)
    txt(x0 + 56, y0 + 37.5, "Дата", 5)
    rows = [("Разраб.", SIGN1, 32.5), ("Пров.", SIGN2, 27.5),
            ("Т. контр.", "", 22.5), ("Н. контр.", "", 12.5), ("Утв.", "", 7.5)]
    for a, b, yy in rows:
        txt(x0 + 1, y0 + yy, a, 5)
        if b:
            txt(x0 + 18, y0 + yy, b, 5)
    line(x0 + 65, y0 + 40, x0 + 135, y0 + 40)
    txt(x0 + 100, y0 + 47.5, code, 9, bold=True, ha="center")
    txt(x0 + 100, y0 + 28, name1, 8, ha="center")
    txt(x0 + 100, y0 + 18, name2, 8, ha="center")
    line(x0 + 135, y0 + 35, x0 + 185, y0 + 35)
    line(x0 + 135, y0 + 30, x0 + 185, y0 + 30)
    line(x0 + 135, y0 + 15, x0 + 185, y0 + 15)
    line(x0 + 143, y0 + 35, x0 + 143, y0 + 55)
    line(x0 + 162, y0 + 35, x0 + 162, y0 + 55)
    line(x0 + 147, y0 + 15, x0 + 147, y0 + 35)
    line(x0 + 165, y0 + 15, x0 + 165, y0 + 35)
    txt(x0 + 136, y0 + 47.5, "Лит.", 5)
    txt(x0 + 144, y0 + 47.5, "Масса", 5)
    txt(x0 + 163, y0 + 47.5, "Масштаб", 5)
    txt(x0 + 137, y0 + 32.5, "Т", 6, bold=True)
    txt(x0 + 136, y0 + 22.5, "Лист", 5)
    txt(x0 + 148, y0 + 22.5, "Листов", 5)
    txt(x0 + 140, y0 + 7.5, str(sheet), 6, bold=True)
    txt(x0 + 155, y0 + 7.5, str(sheets), 6, bold=True)
    txt(x0 + 136, y0 + 2.5, "ЭВМ, гр. 550503", 5)


def save(fig, path_png, path_pdf):
    fig.savefig(path_png, dpi=200)
    fig.savefig(path_pdf)
    plt.close(fig)
