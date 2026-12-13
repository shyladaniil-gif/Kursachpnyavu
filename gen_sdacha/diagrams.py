# -*- coding: utf-8 -*-
"""Схемы Б/В (А4, 2 листа) и диаграмма классов (А1) — как в образце СДАЧА."""
import os
from diagrams_base import *


def cbr(ax, x, y, text, side="right"):
    """Выноска соединителя -|- К листу N."""
    if side == "right":
        ax.plot([x, x + 3, x + 3, x + 5], [y, y, y + 2, y + 2], lw=0.7, color="black")
        ax.text(x + 6, y + 2, text, fontproperties=FI, fontsize=FSL, ha="left", va="center")
    else:
        ax.plot([x, x - 3, x - 3, x - 5], [y, y, y + 2, y + 2], lw=0.7, color="black")
        ax.text(x - 6, y + 2, text, fontproperties=FI, fontsize=FSL, ha="right", va="center")


def _page(code, name1, name2, sheet, sheets):
    return new_page(None, None, code, name1, name2, sheet, sheets)


# ------------------------------------------------- Приложение Б (поездка)

def build_scheme_B(outdir):
    code, n1, n2 = "ГУИР.550503.002 СА", "Оформление поездки", "Схема алгоритма"
    fig, ax = _page(code, n1, n2, 1, 2)
    sym(ax, "term", 80, 276, 34, 13, "Начало")
    note_box(ax, 116, 276, ["Метод UI::action_trip –", "оформление поездки"], 38)
    sym(ax, "io", 80, 252, 54, 15, "Ввод гос. номера\nавтомобиля")
    sym(ax, "proc", 80, 228, 54, 15, "Таксопарк. Найти автомобиль\nпо гос. номеру")
    sym(ax, "dec", 80, 201, 58, 24, "Автомобиль\nнайден?")
    sym(ax, "proc", 157, 201, 44, 15, "Сообщение\n«Car was not found.»")
    sym(ax, "io", 80, 172, 54, 15, "Ввод даты поездки")
    sym(ax, "dec", 80, 145, 58, 24, "Дата\nкорректна?")
    sym(ax, "proc", 157, 145, 44, 15, "Сообщение об ошибке.\nПовторный ввод")
    sym(ax, "io", 80, 116, 54, 15, "Ввод километража\nпоездки")
    sym(ax, "dec", 80, 89, 58, 24, "Километраж\nв диапазоне?")
    sym(ax, "proc", 157, 89, 44, 15, "Сообщение об ошибке.\nПовторный ввод")
    sym(ax, "conn", 80, 68, 0, 11, "1")
    cbr(ax, 87, 68, "К листу 2", "right")
    sym(ax, "conn", 190, 68, 0, 11, "2")
    cbr(ax, 183, 68, "К листу 2", "left")
    arr(ax, 80, 269, 80, 260)
    arr(ax, 80, 244, 80, 236)
    arr(ax, 80, 220, 80, 213, "Да", -7, 0)
    arr(ax, 109, 201, 134, 201, "Нет", 0, 5)
    arr(ax, 179, 201, 190, 201)
    arr(ax, 80, 189, 80, 180)
    arr(ax, 80, 164, 80, 157, "Да", -7, 0)
    arr(ax, 109, 145, 134, 145, "Нет", 0, 5)
    arr(ax, 179, 145, 190, 145)
    arr(ax, 80, 133, 80, 124)
    arr(ax, 80, 108, 80, 101, "Да", -7, 0)
    arr(ax, 109, 89, 134, 89, "Нет", 0, 5)
    arr(ax, 179, 89, 190, 89)
    ax.plot([80, 80], [77, 74], lw=0.7, color="black")
    ax.plot([190, 190], [201, 74], lw=0.7, color="black")
    for yy in (201, 145, 89):
        ax.plot([190], [yy], marker="o", ms=2, color="black")
    save(fig, os.path.join(outdir, "scheme_b_p1.png"),
         os.path.join(outdir, "scheme_b_p1.pdf"))
    fig, ax = _page(code, n1, n2, 2, 2)
    sym(ax, "conn", 80, 276, 0, 11, "1")
    cbr(ax, 87, 276, "С листа 1", "right")
    sym(ax, "conn", 190, 276, 0, 11, "2")
    cbr(ax, 183, 276, "С листа 1", "left")
    sym(ax, "proc", 80, 250, 54, 17, "Поездка. Установить гос. номер\nи водителя из карточки авто")
    sym(ax, "proc", 80, 224, 54, 15, "Поездка. Установить\nдату и километраж")
    sym(ax, "proc", 80, 198, 54, 15, "Таксопарк. Добавить\nпоездку в журнал")
    sym(ax, "proc", 80, 172, 54, 15, "Вывести сообщение\n«Trip added.»")
    sym(ax, "term", 80, 146, 34, 13, "Конец")
    arr(ax, 80, 269, 80, 259)
    arr(ax, 80, 241, 80, 232)
    arr(ax, 80, 216, 80, 206)
    arr(ax, 80, 190, 80, 180)
    arr(ax, 80, 164, 80, 153)
    ax.plot([190, 190], [269, 146], lw=0.7, color="black")
    ax.plot([190], [198], marker="o", ms=2, color="black")
    arr(ax, 190, 146, 98, 146)
    save(fig, os.path.join(outdir, "scheme_b_p2.png"),
         os.path.join(outdir, "scheme_b_p2.pdf"))


# ------------------------------------- Приложение В (связанные файлы)

def build_scheme_V(outdir):
    code, n1, n2 = "ГУИР.550503.003 СА", "Сохранение в связанные файлы", "Схема алгоритма"
    fig, ax = _page(code, n1, n2, 1, 2)
    sym(ax, "term", 80, 276, 34, 13, "Начало")
    note_box(ax, 116, 276, ["Метод FileStore.save_binary –", "сохранение в связанные файлы"], 38)
    sym(ax, "proc", 80, 252, 54, 15, "Собрать записи по ключам\n(обход дерева)")
    sym(ax, "io", 80, 228, 54, 15, "Открыть или создать\nфайл taxi.dat")
    sym(ax, "proc", 80, 204, 54, 15, "Прочитать и проверить\nзаголовок (TAXIPARK)")
    sym(ax, "dec", 80, 177, 58, 24, "Заголовок\nкорректен?")
    sym(ax, "proc", 157, 177, 44, 17, "Сообщение «Файл повреждён».\nОшибка формата [105]")
    sym(ax, "proc", 80, 146, 54, 17, "Просканировать слоты:\nактивные - таблица,\nсвободные - список")
    sym(ax, "proc", 80, 116, 54, 17, "Слот для каждой записи:\nперезаписать, занять\nсвободный или дописать")
    sym(ax, "conn", 80, 92, 0, 11, "1")
    cbr(ax, 87, 92, "К листу 2", "right")
    sym(ax, "conn", 190, 92, 0, 11, "2")
    cbr(ax, 183, 92, "К листу 2", "left")
    arr(ax, 80, 269, 80, 260)
    arr(ax, 80, 244, 80, 236)
    arr(ax, 80, 220, 80, 212)
    arr(ax, 80, 196, 80, 189, "Да", -7, 0)
    arr(ax, 109, 177, 134, 177, "Нет", 0, 5)
    arr(ax, 179, 177, 190, 177)
    arr(ax, 80, 165, 80, 155)
    arr(ax, 80, 137, 80, 125)
    ax.plot([80, 80], [107, 98], lw=0.7, color="black")
    ax.plot([190, 190], [177, 98], lw=0.7, color="black")
    ax.plot([190], [177], marker="o", ms=2, color="black")
    save(fig, os.path.join(outdir, "scheme_v_p1.png"),
         os.path.join(outdir, "scheme_v_p1.pdf"))
    fig, ax = _page(code, n1, n2, 2, 2)
    sym(ax, "conn", 80, 276, 0, 11, "1")
    cbr(ax, 87, 276, "С листа 1", "right")
    sym(ax, "conn", 190, 276, 0, 11, "2")
    cbr(ax, 183, 276, "С листа 1", "left")
    sym(ax, "proc", 80, 250, 54, 15, "Перестроить список\nсвободных слотов")
    sym(ax, "proc", 80, 226, 54, 15, "Записать заголовок\n(кол-во, голова списка)")
    sym(ax, "io", 80, 202, 54, 15, "Записать индекс\ntaxi.idx «номер-смещение»")
    sym(ax, "io", 80, 178, 54, 15, "Сохранить журнал поездок\nв trips.dat")
    sym(ax, "proc", 80, 154, 54, 15, "Вывести сообщение\n«Saved N car(s) to taxi.dat.»")
    sym(ax, "term", 80, 128, 34, 13, "Конец")
    arr(ax, 80, 269, 80, 258)
    arr(ax, 80, 242, 80, 234)
    arr(ax, 80, 218, 80, 210)
    arr(ax, 80, 194, 80, 186)
    arr(ax, 80, 170, 80, 162)
    arr(ax, 80, 146, 80, 135)
    ax.plot([190, 190], [269, 128], lw=0.7, color="black")
    ax.plot([190], [202], marker="o", ms=2, color="black")
    arr(ax, 190, 128, 98, 128)
    save(fig, os.path.join(outdir, "scheme_v_p2.png"),
         os.path.join(outdir, "scheme_v_p2.pdf"))


# ------------------------------------------- Диаграмма классов (А1)

def build_class_A1(outdir):
    code, n1, n2 = "ГУИР.550503.001 РР", "Учет автомобилей в таксопарке", "Диаграмма классов"
    fig, ax = new_page(None, None, code, n1, n2, 1, 1, wide=True)

    def cls(cx, cy, w, name, fields, methods, abstract=False):
        lh = 8.0
        h = 24 + lh * len(fields) + lh * len(methods)
        ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fill=False, lw=1.0, color="black"))
        ax.plot([cx - w / 2, cx + w / 2], [cy + h / 2 - 8] * 2, lw=0.8, color="black")
        ax.plot([cx - w / 2, cx + w / 2], [cy + h / 2 - 8 - lh * len(fields)] * 2,
                lw=0.8, color="black")
        nm = "{abstract} " + name if abstract else name
        ax.text(cx, cy + h / 2 - 4, nm, fontproperties=FIB, fontsize=12,
                ha="center", va="center")
        yy = cy + h / 2 - 8 - lh / 2
        for f in fields:
            ax.text(cx - w / 2 + 3, yy, f, fontproperties=FI, fontsize=9, ha="left", va="center")
            yy -= lh
        yy -= 3
        for m in methods:
            ax.text(cx - w / 2 + 3, yy, m, fontproperties=FI, fontsize=9, ha="left", va="center")
            yy -= lh
        return cy - h / 2, cy + h / 2

    def arrow(x1, y1, x2, y2):
        arr(ax, x1, y1, x2, y2)

    # центральный столбец: иерархия наследования
    veh = cls(420, 520, 76, "Vehicle",
        ["- brand, color, year", "- mileage, fuelType", "- fuelConsumption"],
        ["+ input() = 0", "+ print_full() = 0", "+ clone() = 0",
         "+ to_record(); cost_per_km()"], True)
    car = cls(420, 425, 76, "Car", ["- model : string"],
        ["+ input(); print_full()", "+ print_row(); to_text()"])
    taxi = cls(420, 330, 76, "TaxiCar",
        ["- stateNumber, vin", "- insuranceEnd, status", "- tariff, driverName",
         "- driverLicense, experience"],
        ["+ get/set всех полей", "+ to_record(); from_record()", "+ create(type)"])
    s1 = cls(280, 225, 62, "SedanTaxi", ["- trunkVolume"], ["+ type_name(); eco=false"])
    s2 = cls(420, 225, 62, "MinivanTaxi", ["- seats"], ["+ type_name(); eco=false"])
    s3 = cls(560, 225, 62, "ElectricTaxi", ["- batteryCapacity"],
        ["+ forced_fuel_type()", "+ eco=true; −10 %"])
    arrow(420, car[1], 420, veh[0])
    arrow(420, taxi[1], 420, car[0])
    arrow(280, s1[1], 392, taxi[0])
    arrow(420, s2[1], 420, taxi[0])
    arrow(560, s3[1], 448, taxi[0])
    ax.text(432, 478, "наследование", fontproperties=FI, fontsize=9)
    # правый блок: парк/контейнер/хранилище
    park = cls(700, 520, 78, "TaxiPark",
        ["- tree : Container<CarItem>", "- vinIndex : map", "- undoLog : deque",
         "- tripLog : vector"],
        ["+ add/remove/edit/undo", "+ find*; sorted(key)", "+ statistics*; filter()",
         "+ add_trip(); trip_list()"])
    cont = cls(700, 415, 78, "Container<T>", ["- root : Node*", "- count"],
        ["+ add/remove/find", "+ begin() : Iterator"])
    it = cls(700, 340, 78, "Iterator<T>", ["- stack : vector<Node*>"],
        ["+ operator++/==/*"])
    alg = cls(800, 300, 58, "Algorithm", ["(шаблоны)"],
        ["+ for_each()", "+ count_if()", "+ filter()", "+ is_sorted()"])
    item = cls(700, 265, 78, "CarItem",
        ["- key : string", "- value : shared_ptr<TaxiCar>"],
        ["+ getKey(); get()", "+ operator<, ==, >"])
    fs = cls(800, 205, 58, "FileStore", ["(константы формата)"],
        ["+ save_binary(); load_binary()", "+ save_text(); load_text()",
         "+ save/load_trips_*()"])
    raw = cls(800, 130, 58, "RawRecord / RawTrip", ["- фикс. поля 272/80 байт"],
        ["+ сериализация"])
    arrow(700, cont[1], 700, park[0])
    arrow(700, it[1], 700, cont[0])
    arrow(700, item[1], 700, it[0])
    arrow(739, 300, 771, 305)
    arrow(739, park[0], 771, fs[1] + 6)
    arrow(800, fs[0], 800, raw[1])
    # левый блок: исключения и UI
    exc = cls(120, 520, 66, "MyException", ["- code : ErrorCode", "- message, detail"],
        ["+ what(); getCode()"])
    ei = cls(120, 445, 66, "Exc_input / Exc_file", ["(ошибки ввода и файлов)"], [])
    ec = cls(120, 398, 66, "Exc_container", ["(ошибки контейнера)"], [])
    cls(120, 330, 66, "ErrorCode", ["INVALID_INPUT : 100", "INVALID_FORMAT : 105",
        "FILE_NOT_FOUND : 102", "CONTAINER_EMPTY : 301"], [])
    arrow(120, ei[1], 120, exc[0])
    arrow(120, ec[1], 120, exc[0])
    ui = cls(120, 120, 66, "UI (main.cpp)", ["(консольный интерфейс)"],
        ["+ action_add/show/find", "+ action_edit/reports/trips"])
    si = cls(300, 120, 74, "SafeInput", ["(безопасный ввод)"],
        ["+ read_int/real/date/code", "+ parse_long/double/date"])
    dt = cls(500, 120, 66, "Date / Trip", ["- day, month, year", "- distance"],
        ["+ operator<, ==", "+ to_string()"])
    save(fig, os.path.join(outdir, "class_a1.png"), os.path.join(outdir, "class_a1.pdf"))


def build_all(outdir):
    build_scheme_B(outdir)
    build_scheme_V(outdir)
    build_class_A1(outdir)
