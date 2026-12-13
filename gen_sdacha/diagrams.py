# -*- coding: utf-8 -*-
"""Рендер чертежей А3 (ЕСПД рамка+штамп) — печатные копии к vsdx."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon, Circle
import matplotlib.font_manager as fm
import os

MPF = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
FONT = fm.FontProperties(fname=os.path.join(MPF, "DejaVuSerif.ttf"))
FONTB = fm.FontProperties(fname=os.path.join(MPF, "DejaVuSerif-Bold.ttf"))

W, H = 420, 297  # А3 landscape (мм)

def frame(ax):
    ax.add_patch(Rectangle((20, 5), W - 25, H - 10, fill=False, lw=1.0))

def stamp_a(ax, code, name2, lit="Т", sheet="—", sheets="1"):
    """Штамп ЕСПД 185x55 (рис. 3.1а) в правом нижнем углу рамки."""
    x0, y0 = W - 5 - 185, 5   # 230, 5
    ax.add_patch(Rectangle((x0, y0), 185, 55, fill=False, lw=0.8))
    def line(x1, y1, x2, y2):
        ax.plot([x1, x2], [y1, y2], lw=0.5, color="black")
    def txt(x, y, s, size=4.4, bold=False, ha="left", va="center"):
        ax.text(x, y, s, fontproperties=FONTB if bold else FONT, fontsize=size,
                ha=ha, va=va, linespacing=1.25)
    # колонки: левый блок 65 (7|10|23|15|10), средний 70, правый 50
    for xx in (x0 + 7, x0 + 17, x0 + 40, x0 + 55, x0 + 65, x0 + 135):
        line(xx, y0, xx, y0 + 55)
    # строки левого блока: 5мм сетка 0..55
    for yy in (5, 10, 15, 20, 25, 30, 35, 40, 45, 50):
        line(x0, y0 + yy, x0 + 65, y0 + yy)
    # шапка (строка 35..40)
    txt(x0 + 8, y0 + 37.5, "Изм.", size=3.6); txt(x0 + 18, y0 + 37.5, "Л.", size=3.6)
    txt(x0 + 22, y0 + 37.5, "№ докум.", size=3.6); txt(x0 + 42, y0 + 37.5, "Подп.", size=3.6)
    txt(x0 + 56, y0 + 37.5, "Дата", size=3.6)
    # строки сверху вниз: Разраб. (30..35), Пров., Т.контр., Реценз., Н.контр., Утв.
    rows = [("Разраб.", "Шило", 32.5), ("Пров.", "Ковальчук", 27.5),
            ("Т.контр.", "", 22.5), ("Реценз.", "", 17.5),
            ("Н.контр.", "", 12.5), ("Утв.", "", 7.5)]
    for a, b, yy in rows:
        txt(x0 + 1, y0 + yy, a, size=3.4)
        if b:
            txt(x0 + 17.5, y0 + yy, b, size=3.4)
    # средний блок
    line(x0 + 65, y0 + 40, x0 + 135, y0 + 40)
    txt(x0 + 100, y0 + 47.5, code, size=5, ha="center")
    txt(x0 + 100, y0 + 27, name2.split("\n")[0], size=5, ha="center")
    if "\n" in name2:
        txt(x0 + 100, y0 + 20, name2.split("\n")[1], size=5, ha="center")
    # правый блок: Лит|Масса|Масштаб (5+15), Лист|Листов (5+15), ЭВМ (15)
    line(x0 + 135, y0 + 35, x0 + 185, y0 + 35)   # под шапкой Лит/Масса/Масштаб
    line(x0 + 135, y0 + 30, x0 + 185, y0 + 30)   # низ значений верхнего ряда
    line(x0 + 135, y0 + 15, x0 + 185, y0 + 15)   # низ Лист/Листов значений
    line(x0 + 150, y0 + 35, x0 + 150, y0 + 55)   # Масса|Масштаб
    line(x0 + 152, y0 + 15, x0 + 152, y0 + 35)   # Лист|Листов
    txt(x0 + 136, y0 + 47.5, "Лит.", size=3.6)
    txt(x0 + 151, y0 + 47.5, "Масса", size=3.6)
    txt(x0 + 168, y0 + 47.5, "Масштаб", size=3.6)
    txt(x0 + 137, y0 + 32.5, lit, size=5)
    txt(x0 + 153, y0 + 22.5, "Лист", size=3.6)
    txt(x0 + 166, y0 + 22.5, "Листов", size=3.6)
    txt(x0 + 154, y0 + 7.5, sheet, size=5)
    txt(x0 + 168, y0 + 7.5, sheets, size=5)
    txt(x0 + 137, y0 + 7.5, "ЭВМ, гр. 550503", size=4)

# ---------------------------------------------------------------- символы

def sym(ax, kind, cx, cy, w, h, s, fs=5.6):
    if kind == "term":
        ax.add_patch(FancyBboxPatch((cx - w / 2 + h / 2, cy - h / 2), w - h, h,
                                    boxstyle=f"round,pad={h/2}", fill=False, lw=0.9))
    elif kind == "proc":
        ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fill=False, lw=0.9))
    elif kind == "io":
        sk = h * 0.4
        ax.add_patch(Polygon([(cx - w / 2 + sk, cy - h / 2), (cx + w / 2, cy - h / 2),
                              (cx + w / 2 - sk, cy + h / 2), (cx - w / 2, cy + h / 2)],
                             fill=False, lw=0.9))
    elif kind == "dec":
        ax.add_patch(Polygon([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2),
                              (cx - w / 2, cy)], fill=False, lw=0.9))
    elif kind == "rect":
        ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fill=False, lw=0.8))
        return
    ax.text(cx, cy, s, fontproperties=FONT, fontsize=fs, ha="center", va="center",
            linespacing=1.3)

def arr(ax, x1, y1, x2, y2, lab=None, lx=0, ly=0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=0.8, shrinkA=0, shrinkB=0,
                                mutation_scale=7))
    if lab:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, lab, fontproperties=FONTB,
                fontsize=5, ha="center", va="center")

def new_sheet(path_png, path_pdf, code, name2):
    fig = plt.figure(figsize=(W / 25.4, H / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    frame(ax)
    stamp_a(ax, code, name2)
    return fig, ax

def save(fig, path_png, path_pdf):
    fig.savefig(path_png, dpi=200)
    fig.savefig(path_pdf)
    plt.close(fig)

# ---------------------------------------------------------------- схемы

def build_scheme_B(outdir):
    fig, ax = new_sheet(None, None, "ГУИР.550503.002 СА",
                        "Оформление поездки\nСхема алгоритма")
    sym(ax, "term", 60, 258, 30, 12, "Начало", 5.6)
    sym(ax, "io", 115, 258, 50, 14, "Ввод гос. номера\nавтомобиля")
    sym(ax, "proc", 170, 258, 50, 14, "Таксопарк. Найти автомобиль\nпо гос. номеру")
    sym(ax, "dec", 225, 258, 52, 22, "Автомобиль\nнайден?")
    sym(ax, "proc", 280, 258, 50, 16, "Поездка. Установить\nгос. номер = номеру\nнайденного авто")
    sym(ax, "proc", 335, 258, 50, 16, "Поездка. Скопировать\nводителя из карточки\nавтомобиля")
    sym(ax, "io", 382, 258, 48, 14, "Ввод даты поездки")
    sym(ax, "io", 382, 158, 48, 14, "Ввод километража\nпоездки")
    sym(ax, "dec", 335, 158, 52, 22, "Километраж\nв диапазоне?")
    sym(ax, "proc", 280, 158, 50, 14, "Поездка. Установить\nкилометраж")
    sym(ax, "proc", 225, 158, 50, 14, "Таксопарк. Добавить\nпоездку в журнал")
    sym(ax, "proc", 170, 158, 50, 14, "Вывести сообщение\n«Trip added.»")
    sym(ax, "term", 115, 158, 30, 12, "Конец", 5.6)
    sym(ax, "proc", 225, 210, 46, 12, "Вывести\n«Car was not found.»")
    sym(ax, "term", 225, 188, 26, 10, "Конец", 5)
    sym(ax, "proc", 335, 110, 46, 12, "Вывести ошибку\nи повторить ввод")
    arr(ax, 75, 258, 89, 258)
    arr(ax, 141, 258, 144, 258)
    arr(ax, 196, 258, 198, 258)
    arr(ax, 252, 258, 254, 258, "да", 0, 4)
    arr(ax, 306, 258, 309, 258)
    arr(ax, 361, 258, 364, 258)
    arr(ax, 225, 246, 225, 217, "нет", 5, 0)
    arr(ax, 225, 203, 225, 194)
    arr(ax, 382, 250, 382, 166)
    arr(ax, 364, 158, 361, 158, "да", 0, 4)
    arr(ax, 308, 158, 305, 158)
    arr(ax, 252, 158, 254, 158)
    arr(ax, 198, 158, 196, 158)
    arr(ax, 141, 158, 144, 158)
    arr(ax, 335, 146, 335, 117, "нет", 5, 0)
    arr(ax, 359, 110, 389, 110)
    arr(ax, 389, 110, 389, 150)
    save(fig, os.path.join(outdir, "scheme_b.png"), os.path.join(outdir, "scheme_b.pdf"))

def build_scheme_V(outdir):
    fig, ax = new_sheet(None, None, "ГУИР.550503.003 СА",
                        "Сохранение данных\nв связанные файлы. Схема алгоритма")
    sym(ax, "term", 60, 258, 30, 12, "Начало", 5.6)
    sym(ax, "proc", 115, 258, 50, 14, "Таксопарк. Собрать записи\nпо ключам (обход дерева)")
    sym(ax, "io", 170, 258, 50, 14, "Открыть или создать\nфайл taxi.dat")
    sym(ax, "proc", 225, 258, 50, 14, "Прочитать и проверить\nзаголовок (TAXIPARK)")
    sym(ax, "dec", 280, 258, 52, 22, "Заголовок\nкорректен?")
    sym(ax, "proc", 335, 258, 50, 16, "Просканировать слоты:\nактивные → таблица,\nсвободные → список")
    sym(ax, "io", 382, 258, 48, 14, "Слот для каждой\nзаписи")
    sym(ax, "proc", 382, 158, 48, 16, "Перезаписать слот,\nзанять свободный\nили дописать")
    sym(ax, "proc", 335, 158, 50, 14, "Перестроить список\nсвободных слотов")
    sym(ax, "proc", 280, 158, 50, 14, "Записать заголовок\n(кол-во, голова списка)")
    sym(ax, "io", 225, 158, 50, 14, "Записать индекс\ntaxi.idx «номер→смещение»")
    sym(ax, "io", 170, 158, 50, 14, "Сохранить журнал\nпоездок в trips.dat")
    sym(ax, "proc", 115, 158, 50, 14, "Вывести\n«Saved N car(s)…»")
    sym(ax, "term", 60, 158, 30, 12, "Конец", 5.6)
    sym(ax, "proc", 280, 210, 46, 12, "Вывести ошибку\n[ code 105 ]")
    sym(ax, "term", 280, 188, 26, 10, "Конец", 5)
    arr(ax, 75, 258, 89, 258)
    arr(ax, 141, 258, 144, 258)
    arr(ax, 196, 258, 198, 258)
    arr(ax, 252, 258, 254, 258, "да", 0, 4)
    arr(ax, 307, 258, 309, 258)
    arr(ax, 361, 258, 364, 258)
    arr(ax, 280, 246, 280, 217, "нет", 5, 0)
    arr(ax, 280, 203, 280, 194)
    arr(ax, 382, 250, 382, 167)
    arr(ax, 364, 158, 361, 158, "да", 0, 4)
    arr(ax, 308, 158, 305, 158)
    arr(ax, 252, 158, 254, 158)
    arr(ax, 198, 158, 196, 158)
    arr(ax, 141, 158, 144, 158)
    save(fig, os.path.join(outdir, "scheme_v.png"), os.path.join(outdir, "scheme_v.pdf"))

# ---------------------------------------------------------------- диаграмма классов

def cls_box(ax, x, y, w, name, fields, methods, abstract=False):
    """x,y — центр поля ИМЕНИ (верх блока)."""
    lh = 4.2
    h = 11.5 + lh * len(fields) + lh * len(methods)
    ax.add_patch(Rectangle((x - w / 2, y - h + 5), w, h, fill=False, lw=0.8))
    ax.plot([x - w / 2, x + w / 2], [y - 4, y - 4], lw=0.6)
    ax.plot([x - w / 2, x + w / 2], [y - 4 - lh * len(fields)] * 2, lw=0.6)
    nm = "{abstract} " + name if abstract else name
    ax.text(x, y - 0.2, nm, fontproperties=FONTB, fontsize=6, ha="center", va="center")
    yy = y - 4 - lh / 2 - 1
    for f in fields:
        ax.text(x - w / 2 + 1.5, yy, f, fontproperties=FONT, fontsize=4.4, ha="left", va="center")
        yy -= lh
    yy -= 1.5
    for m in methods:
        ax.text(x - w / 2 + 1.5, yy, m, fontproperties=FONT, fontsize=4.4, ha="left", va="center")
        yy -= lh
    return y - h + 5  # низ блока

def build_class_diagram(outdir):
    fig, ax = new_sheet(None, None, "ГУИР.550503.001 РР",
                        "Учет автомобилей в таксопарке\nДиаграмма классов")
    b_veh = cls_box(ax, 181, 283, 64, "Vehicle",
        ["- brand, color, year", "- mileage, fuelType", "- fuelConsumption"],
        ["+ input() = 0", "+ print_full() = 0", "+ clone() = 0", "+ to_record(); cost_per_km()"], True)
    b_car = cls_box(ax, 181, 222, 64, "Car", ["- model : string"],
        ["+ input(); print_full()", "+ print_row(); to_text()"])
    b_taxi = cls_box(ax, 181, 162, 64, "TaxiCar",
        ["- stateNumber, vin", "- insuranceEnd, status", "- tariff, driverName",
         "- driverLicense, experience"],
        ["+ get/set всех полей", "+ to_record(); from_record()", "+ create(type)"])
    b1 = cls_box(ax, 66, 88, 52, "SedanTaxi", ["- trunkVolume"], ["+ type_name(); eco=false"])
    b2 = cls_box(ax, 131, 88, 52, "MinivanTaxi", ["- seats"], ["+ type_name(); eco=false"])
    b3 = cls_box(ax, 196, 88, 52, "ElectricTaxi", ["- batteryCapacity"],
                 ["+ forced_fuel_type()", "+ eco=true; −10 %"])
    arr(ax, 181, 222, 181, b_veh + 1)
    arr(ax, 181, 162, 181, b_car + 1)
    arr(ax, 66, 88 - 12, 168, b_taxi + 1)
    arr(ax, 131, 88 - 12, 178, b_taxi + 1)
    arr(ax, 196, 88 - 12, 191, b_taxi + 1)
    ax.text(186, 200, "наследование", fontproperties=FONT, fontsize=4.4)
    b_park = cls_box(ax, 288, 283, 66, "TaxiPark",
        ["- tree : Container<CarItem>", "- vinIndex : map", "- undoLog : deque",
         "- tripLog : vector"],
        ["+ add/remove/edit/undo", "+ find*; sorted(key)", "+ statistics*; filter()",
         "+ add_trip(); trip_list()"])
    b_cont = cls_box(ax, 288, 214, 66, "Container<T>", ["- root : Node*", "- count"],
                     ["+ add/remove/find", "+ begin() : Iterator"])
    b_it = cls_box(ax, 288, 168, 66, "Iterator<T>", ["- stack : vector<Node*>"],
                   ["+ operator++/==/*"])
    cls_box(ax, 356, 212, 56, "Algorithm", ["(шаблоны)"],
            ["+ for_each()", "+ count_if()", "+ filter()", "+ is_sorted()"])
    b_item = cls_box(ax, 288, 116, 66, "CarItem",
        ["- key : string", "- value : shared_ptr<TaxiCar>"],
        ["+ getKey(); get()", "+ operator<, ==, >"])
    arr(ax, 288, b_park + 1, 288, 214 + 12)
    arr(ax, 288, 168 - 12, 288, b_item + 1)
    arr(ax, 321, 180, 340, 202)
    b_fs = cls_box(ax, 356, 152, 56, "FileStore", ["(константы формата)"],
        ["+ save_binary(); load_binary()", "+ save_text(); load_text()", "+ save/load_trips_*()"])
    cls_box(ax, 356, 100, 56, "RawRecord / RawTrip", ["- фикс. поля 272/80 байт"],
            ["+ сериализация"])
    arr(ax, 356, b_fs + 1, 356, 100 + 12)
    arr(ax, 321, b_park + 8, 345, b_fs + 26)
    b_exc = cls_box(ax, 57, 283, 55, "MyException", ["- code : ErrorCode", "- message, detail"],
                    ["+ what(); getCode()"])
    cls_box(ax, 57, 232, 55, "Exc_input / Exc_file", ["(ошибки ввода и файлов)"], [])
    cls_box(ax, 57, 208, 55, "Exc_container", ["(ошибки контейнера)"], [])
    cls_box(ax, 57, 172, 55, "ErrorCode", ["INVALID_INPUT : 100", "INVALID_FORMAT : 105",
            "FILE_NOT_FOUND : 102", "CONTAINER_EMPTY : 301"], [])
    arr(ax, 57, 232 - 8, 57, b_exc + 1)
    arr(ax, 57, 208 - 8, 57, b_exc + 1)
    cls_box(ax, 121, 52, 62, "SafeInput", ["(безопасный ввод)"],
            ["+ read_int/real/date/code", "+ parse_long/double/date"])
    cls_box(ax, 200, 52, 52, "Date / Trip", ["- day, month, year", "- distance"],
            ["+ operator<, ==", "+ to_string()"])
    cls_box(ax, 57, 48, 52, "UI (main.cpp)", ["(консольный интерфейс)"],
            ["+ action_add/show/find", "+ action_edit/reports/trips"])
    save(fig, os.path.join(outdir, "class_diagram.png"), os.path.join(outdir, "class_diagram.pdf"))

def build_scheme_ui(outdir):
    """Схема UI — вклейка (А4 landscape, без штампа), 3 страницы."""
    def page(path_png, path_pdf, rows, caption):
        fig = plt.figure(figsize=(297 / 25.4, 210 / 25.4))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 297); ax.set_ylim(0, 210); ax.axis("off")
        for (kind, x, y, w, h, s, t) in rows:
            if t == "arr":
                arr(ax, x, y, w, h, s if s else None)
            else:
                sym(ax, kind, x, y, w, h, s, 6.2)
        fig.text(0.5, 0.975, caption, fontproperties=FONTB, fontsize=10, ha="center")
        fig.savefig(path_png, dpi=200)
        fig.savefig(path_pdf)
        plt.close(fig)

    p1 = [
        ("term", 30, 180, 34, 14, "Начало", ""),
        ("io", 120, 180, 74, 16, "Вывести главное меню", ""),
        ("proc", 210, 180, 74, 16, "Ввод кода действия", ""),
        ("io", 30, 120, 60, 14, "Вывести ошибку ввода", ""),
        ("proc", 120, 120, 74, 16, "Проверить корректность\nкода действия", ""),
        ("dec", 235, 120, 60, 26, "Код корректен?", ""),
        ("proc", 30, 60, 60, 14, "Вывести меню отчетов", ""),
        ("proc", 120, 60, 74, 16, "Выбрать и запустить\nсоответствующий отчет", ""),
        ("arr", 47, 180, 103, 180, "", ""),
        ("arr", 157, 180, 188, 180, "", ""),
        ("arr", 235, 180, 235, 133, "", ""),
        ("arr", 205, 120, 235, 120, "нет", ""),
        ("arr", 30, 113, 30, 67, "", ""),
        ("arr", 60, 60, 102, 60, "", ""),
        ("arr", 157, 60, 120, 20, "", ""),
    ]
    page(os.path.join(outdir, "scheme_ui_1.png"), os.path.join(outdir, "scheme_ui_1.pdf"), p1,
         "Схема UI (1 из 3) — главное меню")

    p2 = [
        ("proc", 30, 180, 60, 16, "Показать меню\nфайловых операций", ""),
        ("io", 120, 180, 70, 16, "Ввод кода файловой\nоперации", ""),
        ("dec", 235, 180, 60, 26, "Код\nкорректен?", ""),
        ("io", 30, 120, 60, 14, "Вывести ошибку ввода", ""),
        ("io", 120, 120, 70, 16, "Ввод имени файла", ""),
        ("dec", 235, 120, 60, 26, "Имя\nкорректно?", ""),
        ("io", 120, 60, 70, 16, "Ввод имени файла для\nсохранения журнала поездок", ""),
        ("proc", 30, 60, 60, 16, "Вызвать соответствующую\nфункцию FileStore", ""),
        ("arr", 60, 180, 103, 180, "", ""),
        ("arr", 157, 180, 188, 180, "", ""),
        ("arr", 235, 180, 235, 133, "", ""),
        ("arr", 205, 120, 235, 120, "нет", ""),
        ("arr", 30, 113, 30, 68, "", ""),
        ("arr", 60, 60, 103, 60, "", ""),
        ("arr", 157, 60, 218, 60, "", ""),
        ("arr", 248, 60, 248, 106, "", ""),
    ]
    page(os.path.join(outdir, "scheme_ui_2.png"), os.path.join(outdir, "scheme_ui_2.pdf"), p2,
         "Схема UI (2 из 3) — файловые операции")

    p3 = [
        ("proc", 30, 180, 60, 16, "Показать меню\nстатистики", ""),
        ("proc", 120, 180, 70, 16, "Выбрать тип статистики", ""),
        ("dec", 235, 180, 60, 26, "Требуется\nфильтр?", ""),
        ("proc", 30, 120, 60, 16, "Запросить и применить\nфильтр", ""),
        ("proc", 120, 120, 70, 16, "Вычислить и вывести\nстатистику", ""),
        ("term", 235, 120, 40, 14, "Возврат", ""),
        ("proc", 120, 60, 70, 16, "Продолжить работу\nили завершить", ""),
        ("term", 235, 60, 40, 14, "Конец", ""),
        ("arr", 60, 180, 103, 180, "", ""),
        ("arr", 157, 180, 188, 180, "", ""),
        ("arr", 235, 180, 235, 133, "да", ""),
        ("arr", 205, 120, 235, 120, "нет", ""),
        ("arr", 30, 113, 30, 68, "", ""),
        ("arr", 60, 120, 103, 120, "", ""),
        ("arr", 157, 113, 157, 68, "", ""),
        ("arr", 190, 60, 214, 60, "", ""),
    ]
    page(os.path.join(outdir, "scheme_ui_3.png"), os.path.join(outdir, "scheme_ui_3.pdf"), p3,
         "Схема UI (3 из 3) — статистика")

def build_all(outdir):
    build_scheme_B(outdir)
    build_scheme_V(outdir)
    build_class_diagram(outdir)
    build_scheme_ui(outdir)

if __name__ == "__main__":
    build_all("/tmp/gen/out")
