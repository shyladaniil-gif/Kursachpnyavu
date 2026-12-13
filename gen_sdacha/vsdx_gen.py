# -*- coding: utf-8 -*-
"""VSDX как в образце СДАЧА: схемы — А4 портрет 2 листа (ГОСТ тип Б, курсив),
   диаграмма классов — А1 landscape. Рамка+штампы ЕСПД собираются из фигур."""
import os, re, shutil, zipfile, uuid

TEMPLATE = "/home/user/Kursachpnyavu/google_drive/Рамка_Структурная_А3 (1).vsdx"
IN = 25.4


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def shape_xml(sid, kind, x, y, w, h, text="", fs=7, bold=False, italic=True,
              lw_pt=1.0, arrows=None, ha=1):
    """x,y — центр (мм, снизу вверх), w,h — размеры (мм)."""
    X, Y, W, H = x / IN, y / IN, w / IN, h / IN
    uid = "{" + str(uuid.uuid4()).upper() + "}"
    style = (1 if bold else 0) + (2 if italic else 0)
    if kind == "line":
        x1, y1, x2, y2 = [v / IN for v in arrows]
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        W, H = abs(x2 - x1) or 0.001, abs(y2 - y1) or 0.001
        flipx = 1 if x2 < x1 else 0
        flipy = 1 if y2 < y1 else 0
        geom = ("<Section N='Geometry' IX='0'><Cell N='NoFill' V='1'/>"
                "<Row T='MoveTo' IX='1'><Cell N='X' V='0' F='Width*0'/><Cell N='Y' V='0' F='Height*0'/></Row>"
                "<Row T='LineTo' IX='2'><Cell N='X' V='%g' F='Width*1'/><Cell N='Y' V='%g' F='Height*1'/></Row></Section>"
                % (W, H))
        body = ("<Cell N='PinX' V='%g'/><Cell N='PinY' V='%g'/><Cell N='Width' V='%g'/><Cell N='Height' V='%g'/>"
                "<Cell N='LocPinX' V='%g' F='Width*0.5'/><Cell N='LocPinY' V='%g' F='Height*0.5'/>"
                "<Cell N='Angle' V='0'/><Cell N='FlipX' V='%d'/><Cell N='FlipY' V='%d'/>"
                % (cx, cy, W, H, W / 2, H / 2, flipx, flipy) +
                "<Cell N='LineWeight' V='%g' U='PT'/>" % lw_pt +
                "<Cell N='EndArrow' V='4'/><Cell N='EndArrowSize' V='2'/>" +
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
                % lw_pt +
                "<Section N='Character'><Row IX='0'>"
                "<Cell N='Font' V='0' F='THEME(\"LatinFont\")'/>"
                "<Cell N='Color' V='#000000'/>"
                "<Cell N='Size' V='%g' U='PT'/>"
                "<Cell N='Style' V='%d'/>"
                "</Row></Section>"
                "<Section N='Paragraph'><Row IX='0'>"
                "<Cell N='HorzAlign' V='%d'/>"
                "</Row></Section>"
                % (fs, style, ha) +
                geom)
        txt = "<Text>%s</Text>" % esc(text) if text else ""
    return ("<Shape ID='%d' Type='Shape' LineStyle='1' FillStyle='1' TextStyle='1' UniqueID='%s'>%s%s</Shape>"
            % (sid, uid, body, txt))


# ------------------------------------------------------------- рамка и штампы

def frame_shapes(w, h):
    S = []
    S.append(shape_xml(1, "rect", 5 + (w - 10) / 2, 5 + (h - 10) / 2, w - 10, h - 10,
                       text="", italic=False, lw_pt=1.2))
    S.append(shape_xml(2, "rect", 20 + (w - 25) / 2, 10 + (h - 15) / 2, w - 25, h - 15,
                       text="", italic=False, lw_pt=0.7))
    return S


def stamp_full_shapes(sid, code, name1, name2, sheet, sheets):
    """Основная надпись 185x55, нижний левый угол рамки (20,5)."""
    S = []
    x0, y0 = 20, 5
    S.append(shape_xml(sid, "rect", x0 + 92.5, y0 + 27.5, 185, 55, italic=False, lw_pt=1.2))

    def ln(x1, y1, x2, y2):
        S.append(shape_xml(0, "line", 0, 0, 0, 0, arrows=(x1, y1, x2, y2), lw_pt=0.5, italic=False))

    def tx(x, y, t, fs=5, bold=False, ha=1):
        S.append(shape_xml(0, "text", x, y, 22, 4, text=t, fs=fs, bold=bold, italic=True, ha=ha))
    for xx in (27, 37, 60, 75, 85, 155):
        ln(xx, y0, xx, y0 + 55)
    for yy in (15, 20, 25, 30, 35, 40, 45, 50):
        ln(x0, y0 + yy, 85, y0 + yy)
    tx(23.5, y0 + 37.5, "Изм.", 5); tx(32, y0 + 37.5, "Лист", 5)
    tx(48, y0 + 37.5, "№ докум.", 5); tx(67, y0 + 37.5, "Подп.", 5)
    tx(80, y0 + 37.5, "Дата", 5)
    for a, b, yy in (("Разраб.", "Шило", 32.5), ("Пров.", "Ковальчук", 27.5),
                     ("Т. контр.", "", 22.5), ("Н. контр.", "", 12.5), ("Утв.", "", 7.5)):
        tx(23, y0 + yy, a, 5)
        if b:
            tx(48, y0 + yy, b, 5)
    ln(85, y0 + 40, 155, y0 + 40)
    tx(120, y0 + 47.5, code, 9, bold=True)
    tx(120, y0 + 28, name1, 8)
    tx(120, y0 + 18, name2, 8)
    for xx in (143, 163, 183):
        ln(x0 + xx, y0 + 35, x0 + xx, y0 + 55)
    ln(155, y0 + 35, 205, y0 + 35)
    ln(155, y0 + 30, 205, y0 + 30)
    ln(155, y0 + 15, 205, y0 + 15)
    ln(167, y0 + 15, 167, y0 + 35)
    ln(185, y0 + 15, 185, y0 + 35)
    tx(158, y0 + 47.5, "Лит.", 5)
    tx(173, y0 + 47.5, "Масса", 5)
    tx(193, y0 + 47.5, "Масштаб", 5)
    tx(159, y0 + 32.5, "Т", 6, bold=True)
    tx(158, y0 + 22.5, "Лист", 5)
    tx(176, y0 + 22.5, "Листов", 5)
    tx(161, y0 + 22.5, str(sheet), 6, bold=True, ha=0)
    tx(177, y0 + 22.5, str(sheets), 6, bold=True, ha=0)
    tx(185, y0 + 7.5, "ЭВМ, гр. 550503", 5)
    return S


def stamp_short_shapes(sid, code, sheet):
    """Надпись последующего листа 185x15."""
    S = []
    x0, y0 = 20, 5
    S.append(shape_xml(sid, "rect", x0 + 92.5, y0 + 7.5, 185, 15, italic=False, lw_pt=1.2))

    def ln(x1, y1, x2, y2):
        S.append(shape_xml(0, "line", 0, 0, 0, 0, arrows=(x1, y1, x2, y2), lw_pt=0.5, italic=False))

    def tx(x, y, t, fs=5, bold=False, ha=1):
        S.append(shape_xml(0, "text", x, y, 22, 4, text=t, fs=fs, bold=bold, italic=True, ha=ha))
    for xx in (27, 37, 60, 75):
        ln(xx, y0, xx, y0 + 15)
    ln(x0, y0 + 10, 85, y0 + 10)
    ln(85, y0, 85, y0 + 15)
    ln(155, y0, 155, y0 + 15)
    ln(185, y0, 185, y0 + 15)
    ln(155, y0 + 7, 205, y0 + 7)
    tx(23.5, y0 + 12.5, "Изм.", 5); tx(32, y0 + 12.5, "Лист", 5)
    tx(48, y0 + 12.5, "№ докум.", 5); tx(67, y0 + 12.5, "Подп.", 5)
    tx(80, y0 + 12.5, "Дата", 5)
    tx(120, y0 + 7.5, code, 9, bold=True)
    tx(158, y0 + 11, "Лист", 5)
    tx(180, y0 + 3.5, str(sheet), 6, bold=True)
    return S


# ------------------------------------------------------------- сборка vsdx

def build_vsdx(out_path, pages):
    """pages: [(page_w_mm, page_h_mm, [shape_xml...]), ...]"""
    work = "/tmp/vsdx_build"
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree("/tmp/vsdx_tpl", work)
    # pages.xml: размеры страниц + добавление страниц
    px = open(os.path.join(work, "visio/pages/pages.xml"), encoding="utf-8").read()
    # первая страница
    parts = re.split(r"(<Page ID='\d+'.*?</Page>)", px, flags=re.S)
    head, first, tail = parts[0], parts[1], "".join(parts[2:])
    pw, ph = pages[0][0], pages[0][1]
    first = re.sub(r"(<Cell N='PageWidth' V=')[^']+(')",
                   lambda m: m.group(1) + str(pw / IN) + m.group(2), first, count=1)
    first = re.sub(r"(<Cell N='PageHeight' V=')[^']+(')",
                   lambda m: m.group(1) + str(ph / IN) + m.group(2), first, count=1)
    extra = ""
    for i, (pw, ph, _) in enumerate(pages[1:], start=1):
        tmpl = first
        tmpl = re.sub(r"Page ID='\d+'", "Page ID='%d'" % (100 + i), tmpl, count=1)
        tmpl = re.sub(r"NameU='[^']*'", "NameU='Page-%d'" % (i + 1), tmpl, count=1)
        tmpl = re.sub(r"Name='[^']*'", "Name='Страница-%d'" % (i + 1), tmpl, count=1)
        tmpl = re.sub(r"UniqueID='\{[^}]*\}'", "UniqueID='{" + str(uuid.uuid4()).upper() + "}'",
                      tmpl, count=1)
        tmpl = re.sub(r"(<Cell N='PageWidth' V=')[^']+(')",
                      lambda m: m.group(1) + str(pw / IN) + m.group(2), tmpl, count=1)
        tmpl = re.sub(r"(<Cell N='PageHeight' V=')[^']+(')",
                      lambda m: m.group(1) + str(ph / IN) + m.group(2), tmpl, count=1)
        extra += tmpl
    px = head + first + extra + tail
    if "</Pages>" not in tail:
        px += "</Pages>"
    open(os.path.join(work, "visio/pages/pages.xml"), "w", encoding="utf-8").write(px)
    # pages rels + content types
    rels = open(os.path.join(work, "visio/pages/_rels/pages.xml.rels"), encoding="utf-8").read()
    ct = open(os.path.join(work, "[Content_Types].xml"), encoding="utf-8").read()
    add_rel = ""
    for i in range(2, len(pages) + 1):
        add_rel += ("<Relationship Id='rId%d' Type='http://schemas.microsoft.com/visio/2010/relationships/page' "
                    "Target='page%d.xml'/>" % (i, i))
        ct = ct.replace("</Types>",
                        "<Override PartName='/visio/pages/page%d.xml' "
                        "ContentType='application/vnd.ms-visio.page+xml'/></Types>" % i)
    rels = rels.replace("</Relationships>", add_rel + "</Relationships>")
    open(os.path.join(work, "visio/pages/_rels/pages.xml.rels"), "w", encoding="utf-8").write(rels)
    open(os.path.join(work, "[Content_Types].xml"), "w", encoding="utf-8").write(ct)
    # страницы
    for i, (_, _, shapes) in enumerate(pages, start=1):
        body = ("<?xml version='1.0' encoding='utf-8' ?>\n"
                "<PageContents xmlns='http://schemas.microsoft.com/office/visio/2012/main' "
                "xmlns:r='http://schemas.openxmlformats.org/officeDocument/2006/relationships' "
                "xml:space='preserve'><Shapes>" + "".join(shapes) +
                "</Shapes></PageContents>")
        open(os.path.join(work, "visio/pages/page%d.xml" % i), "w", encoding="utf-8").write(body)
        if i > 1:
            rdir = os.path.join(work, "visio/pages/_rels")
            open(os.path.join(rdir, "page%d.xml.rels" % i), "w", encoding="utf-8").write(
                "<?xml version='1.0' encoding='UTF-8' standalone='yes'?>\n"
                "<Relationships xmlns='http://schemas.openxmlformats.org/package/2006/relationships'>"
                "</Relationships>")
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(work):
            for f in files:
                fp = os.path.join(root, f)
                z.write(fp, os.path.relpath(fp, work))
    print("vsdx:", out_path, os.path.getsize(out_path))


# ------------------------------------------------------------- данные схем

def arrow(S, x1, y1, x2, y2, lab=None, lx=0, ly=0):
    S.append(shape_xml(0, "line", 0, 0, 0, 0, arrows=(x1, y1, x2, y2), lw_pt=0.7, italic=False))
    if lab:
        S.append(shape_xml(0, "text", (x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly,
                           10, 4, text=lab, fs=6, italic=True))


def box(S, kind, x, y, w, h, t, fs=7):
    S.append(shape_xml(0, kind, x, y, w, h, text=t, fs=fs, italic=True))


def note(S, x, y, lines):
    t = "\n".join(lines)
    S.append(shape_xml(0, "rect", x + 20, y, 38, 5 * len(lines) + 3, text=t,
                       fs=6, italic=True, lw_pt=0.6))
    S.append(shape_xml(0, "line", 0, 0, 0, 0,
                       arrows=(x - 2, y, x + 1, y), lw_pt=0.6, italic=False))


def cbr(S, x, y, text, side="right"):
    if side == "right":
        S.append(shape_xml(0, "line", 0, 0, 0, 0,
                           arrows=(x, y, x + 5, y + 2), lw_pt=0.7, italic=False))
        S.append(shape_xml(0, "text", x + 12, y + 2, 18, 4, text=text, fs=6, italic=True, ha=0))
    else:
        S.append(shape_xml(0, "line", 0, 0, 0, 0,
                           arrows=(x, y, x - 5, y + 2), lw_pt=0.7, italic=False))
        S.append(shape_xml(0, "text", x - 12, y + 2, 18, 4, text=text, fs=6, italic=True, ha=2))


def dot(S, x, y):
    S.append(shape_xml(0, "ellipse", x, y, 1.2, 1.2, text="", italic=False))


def scheme_B_pages():
    code, n1, n2 = "ГУИР.550503.002 СА", "Оформление поездки", "Схема алгоритма"
    P1, P2 = [], []
    S = P1
    S += frame_shapes(210, 297)
    S += stamp_full_shapes(10, code, n1, n2, 1, 2)
    box(S, "round", 80, 276, 34, 13, "Начало")
    note(S, 116, 276, ["Метод UI::action_trip –", "оформление поездки"])
    box(S, "para", 80, 252, 54, 15, "Ввод гос. номера\nавтомобиля")
    box(S, "rect", 80, 228, 54, 15, "Таксопарк. Найти автомобиль\nпо гос. номеру")
    box(S, "diamond", 80, 201, 58, 24, "Автомобиль\nнайден?")
    box(S, "rect", 157, 201, 44, 15, "Сообщение\n«Car was not found.»")
    box(S, "para", 80, 172, 54, 15, "Ввод даты поездки")
    box(S, "diamond", 80, 145, 58, 24, "Дата\nкорректна?")
    box(S, "rect", 157, 145, 44, 15, "Сообщение об ошибке.\nПовторный ввод")
    box(S, "para", 80, 116, 54, 15, "Ввод километража\nпоездки")
    box(S, "diamond", 80, 89, 58, 24, "Километраж\nв диапазоне?")
    box(S, "rect", 157, 89, 44, 15, "Сообщение об ошибке.\nПовторный ввод")
    box(S, "ellipse", 80, 68, 11, 11, "1")
    cbr(S, 87, 68, "К листу 2", "right")
    box(S, "ellipse", 190, 68, 11, 11, "2")
    cbr(S, 183, 68, "К листу 2", "left")
    arrow(S, 80, 269, 80, 260)
    arrow(S, 80, 244, 80, 236)
    arrow(S, 80, 220, 80, 213, "Да", -7, 0)
    arrow(S, 109, 201, 134, 201, "Нет", 0, 5)
    arrow(S, 179, 201, 190, 201)
    arrow(S, 80, 189, 80, 180)
    arrow(S, 80, 164, 80, 157, "Да", -7, 0)
    arrow(S, 109, 145, 134, 145, "Нет", 0, 5)
    arrow(S, 179, 145, 190, 145)
    arrow(S, 80, 133, 80, 124)
    arrow(S, 80, 108, 80, 101, "Да", -7, 0)
    arrow(S, 109, 89, 134, 89, "Нет", 0, 5)
    arrow(S, 179, 89, 190, 89)
    S.append(shape_xml(0, "line", 0, 0, 0, 0, arrows=(80, 77, 80, 74), lw_pt=0.7, italic=False))
    S.append(shape_xml(0, "line", 0, 0, 0, 0, arrows=(190, 201, 190, 74), lw_pt=0.7, italic=False))
    for yy in (201, 145, 89):
        dot(S, 190, yy)
    S = P2
    S += frame_shapes(210, 297)
    S += stamp_short_shapes(11, code, 2)
    box(S, "ellipse", 80, 276, 11, 11, "1")
    cbr(S, 87, 276, "С листа 1", "right")
    box(S, "ellipse", 190, 276, 11, 11, "2")
    cbr(S, 183, 276, "С листа 1", "left")
    box(S, "rect", 80, 250, 54, 17, "Поездка. Установить гос. номер\nи водителя из карточки авто")
    box(S, "rect", 80, 224, 54, 15, "Поездка. Установить\nдату и километраж")
    box(S, "rect", 80, 198, 54, 15, "Таксопарк. Добавить\nпоездку в журнал")
    box(S, "rect", 80, 172, 54, 15, "Вывести сообщение\n«Trip added.»")
    box(S, "round", 80, 146, 34, 13, "Конец")
    arrow(S, 80, 269, 80, 259)
    arrow(S, 80, 241, 80, 232)
    arrow(S, 80, 216, 80, 206)
    arrow(S, 80, 190, 80, 180)
    arrow(S, 80, 164, 80, 153)
    S.append(shape_xml(0, "line", 0, 0, 0, 0, arrows=(190, 269, 190, 146), lw_pt=0.7, italic=False))
    dot(S, 190, 198)
    arrow(S, 190, 146, 98, 146)
    return [(210, 297, P1), (210, 297, P2)]


def scheme_V_pages():
    code, n1, n2 = "ГУИР.550503.003 СА", "Сохранение в связанные файлы", "Схема алгоритма"
    P1, P2 = [], []
    S = P1
    S += frame_shapes(210, 297)
    S += stamp_full_shapes(10, code, n1, n2, 1, 2)
    box(S, "round", 80, 276, 34, 13, "Начало")
    note(S, 116, 276, ["Метод FileStore.save_binary –", "сохранение в связанные файлы"])
    box(S, "rect", 80, 252, 54, 15, "Собрать записи по ключам\n(обход дерева)")
    box(S, "para", 80, 228, 54, 15, "Открыть или создать\nфайл taxi.dat")
    box(S, "rect", 80, 204, 54, 15, "Прочитать и проверить\nзаголовок (TAXIPARK)")
    box(S, "diamond", 80, 177, 58, 24, "Заголовок\nкорректен?")
    box(S, "rect", 157, 177, 44, 17, "Сообщение «Файл повреждён».\nОшибка формата [105]")
    box(S, "rect", 80, 146, 54, 17, "Просканировать слоты:\nактивные - в таблицу,\nсвободные - в список")
    box(S, "rect", 80, 116, 54, 17, "Слот для каждой записи:\nперезаписать, занять\nсвободный или дописать")
    box(S, "ellipse", 80, 92, 11, 11, "1")
    cbr(S, 87, 92, "К листу 2", "right")
    box(S, "ellipse", 190, 92, 11, 11, "2")
    cbr(S, 183, 92, "К листу 2", "left")
    arrow(S, 80, 269, 80, 260)
    arrow(S, 80, 244, 80, 236)
    arrow(S, 80, 220, 80, 212)
    arrow(S, 80, 196, 80, 189, "Да", -7, 0)
    arrow(S, 109, 177, 134, 177, "Нет", 0, 5)
    arrow(S, 179, 177, 190, 177)
    arrow(S, 80, 165, 80, 155)
    arrow(S, 80, 137, 80, 125)
    S.append(shape_xml(0, "line", 0, 0, 0, 0, arrows=(80, 107, 80, 98), lw_pt=0.7, italic=False))
    S.append(shape_xml(0, "line", 0, 0, 0, 0, arrows=(190, 177, 190, 98), lw_pt=0.7, italic=False))
    dot(S, 190, 177)
    S = P2
    S += frame_shapes(210, 297)
    S += stamp_short_shapes(11, code, 2)
    box(S, "ellipse", 80, 276, 11, 11, "1")
    cbr(S, 87, 276, "С листа 1", "right")
    box(S, "ellipse", 190, 276, 11, 11, "2")
    cbr(S, 183, 276, "С листа 1", "left")
    box(S, "rect", 80, 250, 54, 15, "Перестроить список\nсвободных слотов")
    box(S, "rect", 80, 226, 54, 15, "Записать заголовок\n(кол-во, голова списка)")
    box(S, "para", 80, 202, 54, 15, "Записать индекс\ntaxi.idx «номер-смещение»")
    box(S, "para", 80, 178, 54, 15, "Сохранить журнал поездок\nв trips.dat")
    box(S, "rect", 80, 154, 54, 15, "Вывести сообщение\n«Saved N car(s) to taxi.dat.»")
    box(S, "round", 80, 128, 34, 13, "Конец")
    arrow(S, 80, 269, 80, 258)
    arrow(S, 80, 242, 80, 234)
    arrow(S, 80, 218, 80, 210)
    arrow(S, 80, 194, 80, 186)
    arrow(S, 80, 170, 80, 162)
    arrow(S, 80, 146, 80, 135)
    S.append(shape_xml(0, "line", 0, 0, 0, 0, arrows=(190, 269, 190, 128), lw_pt=0.7, italic=False))
    dot(S, 190, 202)
    arrow(S, 190, 128, 98, 128)
    return [(210, 297, P1), (210, 297, P2)]


# ------------------------------------------- Диаграмма классов (А1)

def class_page():
    S = []
    S += frame_shapes(841, 594)
    S += stamp_full_shapes(10, "ГУИР.550503.001 РР", "Учет автомобилей в таксопарке",
                           "Диаграмма классов", 1, 1)

    def cls(cx, cy, w, name, fields, methods, abstract=False):
        lh = 8.0
        h = 24 + lh * len(fields) + lh * len(methods)
        S.append(shape_xml(0, "rect", cx, cy, w, h, italic=False, lw_pt=1.0))
        S.append(shape_xml(0, "line", 0, 0, 0, 0,
                           arrows=(cx - w / 2, cy + h / 2 - 8, cx + w / 2, cy + h / 2 - 8),
                           lw_pt=0.8, italic=False))
        S.append(shape_xml(0, "line", 0, 0, 0, 0,
                           arrows=(cx - w / 2, cy + h / 2 - 8 - lh * len(fields),
                                   cx + w / 2, cy + h / 2 - 8 - lh * len(fields)),
                           lw_pt=0.8, italic=False))
        nm = "{abstract} " + name if abstract else name
        S.append(shape_xml(0, "text", cx, cy + h / 2 - 4, w, 7,
                           text=nm, fs=12, bold=True, italic=True))
        yy = cy + h / 2 - 8 - lh / 2
        for f in fields:
            S.append(shape_xml(0, "text", cx, yy, w, 5,
                               text=f, fs=9, italic=True, ha=0))
            yy -= lh
        yy -= 3
        for m in methods:
            S.append(shape_xml(0, "text", cx, yy, w, 5,
                               text=m, fs=9, italic=True, ha=0))
            yy -= lh
        return cy - h / 2, cy + h / 2

    def arrow2(x1, y1, x2, y2):
        S.append(shape_xml(0, "line", 0, 0, 0, 0, arrows=(x1, y1, x2, y2),
                           lw_pt=1.0, italic=False))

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
        ["+ forced_fuel_type()", "+ eco=true; -10 %"])
    arrow2(420, car[1], 420, veh[0])
    arrow2(420, taxi[1], 420, car[0])
    arrow2(280, s1[1], 392, taxi[0])
    arrow2(420, s2[1], 420, taxi[0])
    arrow2(560, s3[1], 448, taxi[0])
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
    arrow2(700, cont[1], 700, park[0])
    arrow2(700, it[1], 700, cont[0])
    arrow2(700, item[1], 700, it[0])
    arrow2(739, 300, 771, 305)
    arrow2(739, park[0], 771, fs[1] + 6)
    arrow2(800, fs[0], 800, raw[1])
    exc = cls(120, 520, 66, "MyException", ["- code : ErrorCode", "- message, detail"],
        ["+ what(); getCode()"])
    ei = cls(120, 445, 66, "Exc_input / Exc_file", ["(ошибки ввода и файлов)"], [])
    ec = cls(120, 398, 66, "Exc_container", ["(ошибки контейнера)"], [])
    cls(120, 330, 66, "ErrorCode", ["INVALID_INPUT : 100", "INVALID_FORMAT : 105",
        "FILE_NOT_FOUND : 102", "CONTAINER_EMPTY : 301"], [])
    arrow2(120, ei[1], 120, exc[0])
    arrow2(120, ec[1], 120, exc[0])
    cls(120, 120, 66, "UI (main.cpp)", ["(консольный интерфейс)"],
        ["+ action_add/show/find", "+ action_edit/reports/trips"])
    cls(300, 120, 74, "SafeInput", ["(безопасный ввод)"],
        ["+ read_int/real/date/code", "+ parse_long/double/date"])
    cls(500, 120, 66, "Date / Trip", ["- day, month, year", "- distance"],
        ["+ operator<, ==", "+ to_string()"])
    return [(841, 594, S)]


def build_scheme_vsdx(outdir, letter):
    pages = scheme_B_pages() if letter == "B" else scheme_V_pages()
    build_vsdx(os.path.join(outdir, "scheme_%s.vsdx" % letter.lower()), pages)


def build_class_vsdx(outdir):
    build_vsdx(os.path.join(outdir, "class_a1.vsdx"), class_page())
