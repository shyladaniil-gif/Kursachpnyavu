# -*- coding: utf-8 -*-
"""Генерация чертежей .vsdx из шаблона «Рамка_Структурная_А3»: подмена штампа + вставка фигур."""
import os, re, shutil, zipfile, uuid

TEMPLATE = "/home/user/Kursachpnyavu/google_drive/Рамка_Структурная_А3 (1).vsdx"
IN = 25.4  # мм в дюйме

# ------------------------------------------------------------------ XML фигур

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def shape_xml(sid, kind, x, y, w, h, text="", fs=7, bold=False, lw_pt=1.0,
              arrows=None, extra_geom=None):
    """x,y — центр (мм), w,h — размеры (мм). kind: rect|para|diamond|round|line|ellipse."""
    X, Y, W, H = x / IN, y / IN, w / IN, h / IN
    uid = "{" + str(uuid.uuid4()).upper() + "}"
    if kind == "line":
        # линия: x1y1->x2y2 задаются через arrows=(x1,y1,x2,y2) в мм
        x1, y1, x2, y2 = [v / IN for v in arrows]
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        W, H = abs(x2 - x1) or 0.001, abs(y2 - y1) or 0.001
        flipx = 1 if x2 < x1 else 0
        flipy = 1 if y2 < y1 else 0
        geom = ("<Section N='Geometry' IX='0'><Cell N='NoFill' V='1'/>"
                "<Row T='MoveTo' IX='1'><Cell N='X' V='0' F='Width*0'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                "<Row T='LineTo' IX='2'><Cell N='X' V='%g' F='Width*1'/><Cell N='Y' V='%g' F='Height*1'/></Row></Section>"
                % (W, H))
        cells = ("<Cell N='PinX' V='%g'/><Cell N='PinY' V='%g'/><Cell N='Width' V='%g'/><Cell N='Height' V='%g'/>"
                 "<Cell N='LocPinX' V='%g' F='Width*0.5'/><Cell N='LocPinY' V='%g' F='Height*0.5'/>"
                 "<Cell N='Angle' V='0'/><Cell N='FlipX' V='%d'/><Cell N='FlipY' V='%d'/>"
                 % (cx, cy, W, H, W / 2, H / 2, flipx, flipy))
        arrows_cell = "<Cell N='EndArrow' V='4'/><Cell N='EndArrowSize' V='2'/>"
        body = (cells +
                "<Cell N='LineWeight' V='%g' U='PT'/>%s" % (lw_pt, arrows_cell) +
                geom)
        txt = ""
    else:
        if kind == "rect":
            geom = ("<Section N='Geometry' IX='0'><Cell N='NoFill' V='0'/>"
                    "<Row T='MoveTo' IX='1'><Cell N='X' V='0' F='Width*0'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "<Row T='LineTo' IX='2'><Cell N='X' V='%g' F='Width*1'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "<Row T='LineTo' IX='3'><Cell N='X' V='%g' F='Width*1'/><Cell N='Y' V='%g' F='Height*1'/></Row>"
                    "<Row T='LineTo' IX='4'><Cell N='X' V='0' F='Width*0'/><Cell N='Y' V='%g' F='Height*1'/></Row>"
                    "<Row T='LineTo' IX='5'><Cell N='X' V='0' F='Width*0'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "</Section>" % (W, W, H, H))
        elif kind == "round":
            geom = ("<Section N='Geometry' IX='0'><Cell N='NoFill' V='0'/>"
                    "<Row T='MoveTo' IX='1'><Cell N='X' V='%g' F='Width*0.15'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "<Row T='LineTo' IX='2'><Cell N='X' V='%g' F='Width*0.85'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "<Row T='ArcTo' IX='3'><Cell N='X' V='%g' F='Width*1'/><Cell N='Y' V='%g' F='Height*0.5'/>"
                    "<Cell N='A' V='%g' F='Height*0.5'/><Cell N='B' V='%g' F='Height*0.5'/><Cell N='C' V='0'/></Row>"
                    "<Row T='LineTo' IX='4'><Cell N='X' V='%g' F='Width*0.15'/><Cell N='Y' V='%g' F='Height*1'/></Row>"
                    "<Row T='ArcTo' IX='5'><Cell N='X' V='0' F='Width*0'/><Cell N='Y' V='%g' F='Height*0.5'/>"
                    "<Cell N='A' V='%g' F='Height*0.5'/><Cell N='B' V='%g' F='Height*0.5'/><Cell N='C' V='0'/></Row>"
                    "</Section>" % (W * .15, W * .85, W, H / 2, H / 2, H / 2, W * .15, H, H / 2, H / 2, H / 2))
        elif kind == "para":
            sk = W * 0.12
            geom = ("<Section N='Geometry' IX='0'><Cell N='NoFill' V='0'/>"
                    "<Row T='MoveTo' IX='1'><Cell N='X' V='%g' F='Width*0.12'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "<Row T='LineTo' IX='2'><Cell N='X' V='%g' F='Width*1'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "<Row T='LineTo' IX='3'><Cell N='X' V='%g' F='Width*0.88'/><Cell N='Y' V='%g' F='Height*1'/></Row>"
                    "<Row T='LineTo' IX='4'><Cell N='X' V='0' F='Width*0'/><Cell N='Y' V='%g' F='Height*1'/></Row>"
                    "<Row T='LineTo' IX='5'><Cell N='X' V='%g' F='Width*0.12'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "</Section>" % (sk, W, W - sk, H, H, sk))
        elif kind == "diamond":
            geom = ("<Section N='Geometry' IX='0'><Cell N='NoFill' V='0'/>"
                    "<Row T='MoveTo' IX='1'><Cell N='X' V='%g' F='Width*0.5'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "<Row T='LineTo' IX='2'><Cell N='X' V='%g' F='Width*1'/><Cell N='Y' V='%g' F='Height*0.5'/></Row>"
                    "<Row T='LineTo' IX='3'><Cell N='X' V='%g' F='Width*0.5'/><Cell N='Y' V='%g' F='Height*1'/></Row>"
                    "<Row T='LineTo' IX='4'><Cell N='X' V='0' F='Width*0'/><Cell N='Y' V='%g' F='Height*0.5'/></Row>"
                    "<Row T='LineTo' IX='5'><Cell N='X' V='%g' F='Width*0.5'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "</Section>" % (W / 2, W, H / 2, W / 2, H, H / 2, W / 2))
        elif kind == "ellipse":
            geom = ("<Section N='Geometry' IX='0'><Cell N='NoFill' V='0'/>"
                    "<Row T='Ellipse' IX='1'><Cell N='X' V='0'/><Cell N='Y' V='0'/>"
                    "<Cell N='A' V='%g'/><Cell N='B' V='%g'/><Cell N='C' V='%g'/><Cell N='D' V='%g'/></Row>"
                    "</Section>" % (W, H / 2, W, -H / 2))
        elif kind == "text":
            geom = ("<Section N='Geometry' IX='0'><Cell N='NoFill' V='1'/><Cell N='NoLine' V='1'/>"
                    "<Row T='MoveTo' IX='1'><Cell N='X' V='0' F='Width*0'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "<Row T='LineTo' IX='2'><Cell N='X' V='%g' F='Width*1'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                    "</Section>" % W)
        else:
            raise ValueError(kind)
        cells = ("<Cell N='PinX' V='%g'/><Cell N='PinY' V='%g'/><Cell N='Width' V='%g'/><Cell N='Height' V='%g'/>"
                 "<Cell N='LocPinX' V='%g' F='Width*0.5'/><Cell N='LocPinY' V='%g' F='Height*0.5'/>"
                 "<Cell N='Angle' V='0'/><Cell N='FlipX' V='0'/><Cell N='FlipY' V='0'/>"
                 % (X, Y, W, H, W / 2, H / 2))
        body = (cells +
                "<Cell N='LineWeight' V='%g' U='PT'/>"
                "<Cell N='LinePattern' V='1'/>"
                "<Cell N='FillPattern' V='0'/>"
                "<Cell N='Rounding' V='%g' U='MM'/>"
                % (lw_pt, 3 if kind == "round" else 0) +
                "<Section N='Character'><Row IX='0'>"
                "<Cell N='Font' V='Arial' F='THEME(\"LatinFont\")+THEMERESTORE(23)'/>"
                "<Cell N='Color' V='#000000'/>"
                "<Cell N='Size' V='%g' U='PT'/>"
                "<Cell N='Style' V='%d'/>"
                "</Row></Section>"
                "<Section N='Paragraph'><Row IX='0'>"
                "<Cell N='HorzAlign' V='1'/>"
                "</Row></Section>"
                % (fs, 1 if bold else 0) +
                geom)
        txt = "<Text>%s</Text>" % esc(text) if text else ""
    return ("<Shape ID='%d' Type='Shape' LineStyle='1' FillStyle='1' TextStyle='1' UniqueID='%s'>%s%s</Shape>"
            % (sid, uid, body, txt))

# ------------------------------------------------------------------ сборка vsdx

def patch_stamp(page, code, name2, lits="Т", list_val="1"):
    """Подмена текстов штампа: ищем блоки <Text> по «чистому» тексту и заменяем целиком."""
    repl = {
        "ГУИР.6-05-0611-05.517 Э1": code,
        "ЭВМ, гр. 45830x": "ЭВМ, гр. 550503",
        "Иванов": "Шило",
        "Ковшер": "Ковальчук",
        "У": lits,
    }

    def sub(m):
        block = m.group(0)
        inner = block[6:-7]
        plain = re.sub(r"<[^>]+>", "", inner).strip()
        new = None
        if plain in repl:
            new = repl[plain]
        elif plain.startswith("Сумматор"):
            new = name2
        if new is None:
            return block
        return "<Text><cp IX='0'/><pp IX='0'/><tp IX='0'/>%s</Text>" % esc(new)

    return re.sub(r"<Text>.*?</Text>", sub, page, flags=re.S)

def build_vsdx(out_path, code, name2, lits, list_val, shapes_xml):
    work = "/tmp/vsdx_build"
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree("/tmp/vsdx", work)
    p = open(os.path.join(work, "visio/pages/page1.xml"), encoding="utf-8").read()
    p = patch_stamp(p, code, name2, lits, list_val)
    p = p.replace("</Shapes>", shapes_xml + "</Shapes>", 1)
    open(os.path.join(work, "visio/pages/page1.xml"), "w", encoding="utf-8").write(p)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(work):
            for f in files:
                fp = os.path.join(root, f)
                z.write(fp, os.path.relpath(fp, work))
    print("vsdx:", out_path, os.path.getsize(out_path))

# ------------------------------------------------------------------ данные схем

def arrow(x1, y1, x2, y2):
    return shape_xml(0, "line", 0, 0, 0, 0, arrows=(x1, y1, x2, y2))

def label(x, y, t, fs=6):
    return shape_xml(0, "text", x, y, 16, 5, text=t, fs=fs, bold=False)

def _ids(gen):
    n = [1000]
    out = []
    for fn in gen:
        out.append(fn(n[0]))
        n[0] += 1
    return out

def scheme_B_shapes():
    """Оформление поездки — А3 landscape, 2 ряда (змейка)."""
    S = []
    W, H = 50, 14
    def box(kind, x, y, t, w=W, h=H):
        S.append(shape_xml(0, kind, x, y, w, h, text=t, fs=6))
    box("round", 60, 258, "Начало", 30, 12)
    box("para", 115, 258, "Ввод гос. номера\nавтомобиля")
    box("rect", 170, 258, "Таксопарк. Найти автомобиль\nпо гос. номеру")
    box("diamond", 225, 258, "Автомобиль\nнайден?", 52, 22)
    box("rect", 280, 258, "Поездка. Установить\nгос. номер = номеру\nнайденного авто")
    box("rect", 335, 258, "Поездка. Скопировать\nводителя из карточки\nавтомобиля")
    box("para", 390, 258, "Ввод даты поездки")
    box("para", 382, 158, "Ввод километража\nпоездки", 48, 14)
    box("diamond", 335, 158, "Километраж\nв диапазоне?", 52, 22)
    box("rect", 280, 158, "Поездка. Установить\nкилометраж")
    box("rect", 225, 158, "Таксопарк. Добавить\nпоездку в журнал")
    box("rect", 170, 158, "Вывести сообщение\n«Trip added.»")
    box("round", 115, 158, "Конец", 30, 12)
    # ветка «нет» из первого ромба вниз
    box("rect", 225, 210, "Вывести\n«Car was not found.»", 46, 12)
    box("round", 225, 188, "Конец", 26, 10)
    # повтор ввода километража
    box("rect", 335, 110, "Вывести ошибку\nи повторить ввод", 46, 12)
    # стрелки ряд 1 (влево→вправо)
    S.append(arrow(75, 258, 90, 258))
    S.append(arrow(140, 258, 145, 258))
    S.append(arrow(195, 258, 199, 258))
    S.append(arrow(251, 258, 255, 258))
    S.append(arrow(305, 258, 310, 258))
    S.append(arrow(360, 258, 365, 258))
    S.append(label(253, 262, "да", 6))
    # «нет» вниз
    S.append(arrow(225, 247, 225, 216))
    S.append(label(229, 232, "нет", 6))
    S.append(arrow(225, 204, 225, 193))
    # поворот змейки
    S.append(arrow(382, 251, 382, 168))
    # ряд 2 (вправо→влево)
    S.append(arrow(365, 158, 361, 158))
    S.append(label(363, 162, "да", 6))
    S.append(arrow(309, 158, 305, 158))
    S.append(arrow(255, 158, 251, 158))
    S.append(arrow(200, 158, 195, 158))
    S.append(arrow(145, 158, 140, 158))
    # повтор: нет → вниз, назад в ввод километража
    S.append(arrow(335, 147, 335, 116))
    S.append(label(339, 132, "нет", 6))
    S.append(arrow(358, 110, 390, 110))
    S.append(arrow(390, 110, 390, 151))
    return S

def scheme_V_shapes():
    """Сохранение в связанные файлы — А3 landscape, 2 ряда."""
    S = []
    def box(kind, x, y, t, w=50, h=14):
        S.append(shape_xml(0, kind, x, y, w, h, text=t, fs=6))
    box("round", 60, 258, "Начало", 30, 12)
    box("rect", 115, 258, "Таксопарк. Собрать записи\nпо ключам (обход дерева)")
    box("para", 170, 258, "Открыть или создать\nфайл taxi.dat")
    box("rect", 225, 258, "Прочитать и проверить\nзаголовок (TAXIPARK)")
    box("diamond", 280, 258, "Заголовок\nкорректен?", 52, 22)
    box("rect", 335, 258, "Просканировать слоты:\nактивные → таблица,\nсвободные → список")
    box("para", 390, 258, "Слот для каждой\nзаписи")
    box("rect", 382, 158, "Перезаписать слот,\nзанять свободный\nили дописать", 48, 16)
    box("rect", 335, 158, "Перестроить список\nсвободных слотов")
    box("rect", 280, 158, "Записать заголовок\n(кол-во, голова списка)")
    box("para", 225, 158, "Записать индекс\ntaxi.idx «номер→смещение»")
    box("para", 170, 158, "Сохранить журнал\nпоездок в trips.dat")
    box("rect", 115, 158, "Вывести\n«Saved N car(s)…»")
    box("round", 60, 158, "Конец", 30, 12)
    box("rect", 280, 210, "Вывести ошибку\n[ code 105 ]", 46, 12)
    box("round", 280, 188, "Конец", 26, 10)
    S.append(arrow(75, 258, 90, 258))
    S.append(arrow(140, 258, 145, 258))
    S.append(arrow(195, 258, 199, 258))
    S.append(arrow(251, 258, 255, 258))
    S.append(arrow(306, 258, 310, 258))
    S.append(arrow(360, 258, 365, 258))
    S.append(label(308, 262, "да", 6))
    S.append(arrow(280, 247, 280, 216))
    S.append(label(284, 232, "нет", 6))
    S.append(arrow(280, 204, 280, 193))
    S.append(arrow(382, 251, 382, 168))
    S.append(arrow(365, 158, 361, 158))
    S.append(arrow(309, 158, 305, 158))
    S.append(arrow(255, 158, 251, 158))
    S.append(arrow(200, 158, 195, 158))
    S.append(arrow(145, 158, 140, 158))
    return S

def class_diagram_shapes():
    """Диаграмма классов — А3 landscape."""
    S = []
    def cls(x, y, w, name, fields, methods, abstract=False):
        h = 8 + 4.2 * len(fields) + 4.2 * len(methods)
        S.append(shape_xml(0, "rect", x, y, w, h, text="", fs=6))
        nm = "{abstract} " + name if abstract else name
        S.append(shape_xml(0, "text", x, y + h / 2 - 4.5, w - 2, 6, text=nm, fs=7, bold=True))
        yy = y + h / 2 - 4.5 - 5.5
        for f in fields:
            S.append(shape_xml(0, "text", x, yy, w - 2, 4.2, text=f, fs=5))
            yy -= 4.2
        yy -= 1.5
        for m in methods:
            S.append(shape_xml(0, "text", x, yy, w - 2, 4.2, text=m, fs=5))
            yy -= 4.2
        return x, y, w, h

    def inh(x, y_from, x2, y_to):
        S.append(arrow(x, y_from, x2, y_to))

    # иерархия (центр)
    veh = cls(150, 275, 62, "Vehicle", ["- brand, color, year", "- mileage, fuelType",
              "- fuelConsumption"], ["+ input() = 0", "+ print_full() = 0", "+ clone() = 0",
              "+ to_record(); cost_per_km()"], True)
    car = cls(150, 215, 62, "Car", ["- model : string"], ["+ input(); print_full()",
              "+ print_row(); to_text()"])
    taxi = cls(150, 155, 62, "TaxiCar", ["- stateNumber, vin", "- insuranceEnd, status",
               "- tariff, driverName", "- driverLicense, experience"],
               ["+ get/set всех полей", "+ to_record(); from_record()", "+ create(type)"])
    s1 = cls(40, 85, 52, "SedanTaxi", ["- trunkVolume"], ["+ type_name(); eco=false"])
    s2 = cls(105, 85, 52, "MinivanTaxi", ["- seats"], ["+ type_name(); eco=false"])
    s3 = cls(170, 85, 52, "ElectricTaxi", ["- batteryCapacity"],
             ["+ forced_fuel_type()", "+ eco=true; −10 %"])
    inh(181, 215, 181, 243)
    inh(181, 155, 181, 183)
    inh(66, 85, 165, 121)
    inh(131, 85, 178, 121)
    inh(196, 85, 191, 121)
    S.append(label(186, 229, "наследование", 5))
    # парк и контейнеры (правая колонка)
    park = cls(255, 275, 66, "TaxiPark", ["- tree : Container<CarItem>",
               "- vinIndex : map", "- undoLog : deque", "- tripLog : vector"],
               ["+ add/remove/edit/undo", "+ find*; sorted(key)", "+ statistics*; filter()",
               "+ add_trip(); trip_list()"])
    cont = cls(255, 210, 66, "Container<T>", ["- root : Node*", "- count"],
               ["+ add/remove/find", "+ begin() : Iterator"])
    it = cls(255, 168, 66, "Iterator<T>", ["- stack : vector<Node*>"],
             ["+ operator++/==/*"])
    alg = cls(335, 210, 58, "Algorithm", ["(шаблоны)"],
              ["+ for_each()", "+ count_if()", "+ filter()", "+ is_sorted()"])
    item = cls(255, 118, 66, "CarItem", ["- key : string", "- value : shared_ptr<TaxiCar>"],
               ["+ getKey(); get()", "+ operator<, ==, >"])
    inh(288, 243, 288, 210)  # стрелка вниз (не наследование, но сойдёт)
    S.append(arrow(288, 197, 288, 179))
    S.append(arrow(321, 184, 335, 202))
    S.append(arrow(288, 152, 288, 130))
    # хранение
    fs_ = cls(340, 145, 58, "FileStore", ["(константы формата)"],
              ["+ save_binary(); load_binary()", "+ save_text(); load_text()",
               "+ save/load_trips_*()"])
    rec = cls(340, 95, 58, "RawRecord / RawTrip", ["- фикс. поля 272/80 байт"],
              ["+ сериализация"])
    S.append(arrow(369, 117, 369, 107))
    S.append(arrow(321, 275, 340, 265))
    # исключения (левая колонка)
    exc = cls(30, 275, 55, "MyException", ["- code : ErrorCode", "- message, detail"],
              ["+ what(); getCode()"])
    e1 = cls(30, 228, 55, "Exc_input / Exc_file", ["(ошибки ввода и файлов)"], [])
    e2 = cls(30, 205, 55, "Exc_container", ["(ошибки контейнера)"], [])
    ec = cls(30, 170, 55, "ErrorCode", ["INVALID_INPUT : 100", "INVALID_FORMAT : 105",
             "FILE_NOT_FOUND : 102", "CONTAINER_EMPTY : 301"], [])
    inh(57, 228, 57, 241)
    inh(57, 205, 57, 241)
    # вспомогательные (низ)
    si = cls(85, 40, 60, "SafeInput", ["(безопасный ввод)"],
             ["+ read_int/real/date/code", "+ parse_long/double/date"])
    dt = cls(150, 40, 50, "Date / Trip", ["- day, month, year", "- distance"],
             ["+ operator<, ==", "+ to_string()"])
    ui = cls(203, 40, 52, "UI (main.cpp)", ["(консольный интерфейс)"],
             ["+ action_add/show/find", "+ action_edit/reports/trips"])
    S.append(arrow(275, 52, 275, 60))
    return S

if __name__ == "__main__":
    out = "/tmp/gen/out"
    os.makedirs(out, exist_ok=True)
    build_vsdx(os.path.join(out, "3а_Схема_алгоритма_оформления_поездки.vsdx"),
               "ГУИР.550503.002 СА",
               "Оформление поездки\nСхема алгоритма", "Т", "1",
               "".join(scheme_B_shapes()))
    build_vsdx(os.path.join(out, "3б_Схема_алгоритма_сохранения_в_связанные_файлы.vsdx"),
               "ГУИР.550503.003 СА",
               "Сохранение данных в связанные файлы\nСхема алгоритма", "Т", "1",
               "".join(scheme_V_shapes()))
    build_vsdx(os.path.join(out, "6_Диаграмма_классов.vsdx"),
               "ГУИР.550503.001 РР",
               "Учет автомобилей в таксопарке\nДиаграмма классов", "Т", "1",
               "".join(class_diagram_shapes()))
    print("OK")
