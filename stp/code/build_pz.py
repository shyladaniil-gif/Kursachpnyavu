#!/usr/bin/env python3
"""Сборка пояснительной записки по СТП 01-2024 (БГУИР) в формате .docx.

Оформление по п. 2.1.1 / приложению Л СТП:
  поля 30/15/20/20 мм, Tinos (метрический аналог Times New Roman) 14 пт,
  интервал ровно 18 пт, абзацный отступ 12,5 мм, выравнивание по ширине,
  номер страницы внизу справа (10 мм от нижнего края), на титуле/реферате/
  задании номер не проставляется;
  раздел — с новой страницы, заголовок ПРОПИСНЫМИ полужирным, по левому краю
  с абзацного отступа; подраздел — строчными полужирным, с отступа;
  ненумерованные разделы (СОДЕРЖАНИЕ, ВВЕДЕНИЕ, ЗАКЛЮЧЕНИЕ, СПИСОК…,
  ПРИЛОЖЕНИЕ, ВЕДОМОСТЬ) — по центру без отступа;
  между заголовком и текстом — пробельная строка (18 пт);
  таблица — «Таблица N – Название» слева без отступа над таблицей,
  внутри 12 пт, интервал 15 пт; приложения — ПРИЛОЖЕНИЕ Х / (обязательное) /
  заголовок, каждое с новой страницы.

Вход:  content.json  (реферат, задание, разделы, таблицы, приложения)
Выход: ../out/3_Пояснительная_записка.docx (+ PDF собирается отдельно Typst-ом)
"""
import json, os, sys
from docx import Document
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, Cm

DATA = os.path.join(os.path.dirname(__file__), "content.json")
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "out",
                                   "3_Пояснительная_записка.docx"))

FONT = "Tinos"          # метрически = Times New Roman
SIZE = Pt(14)
SIZE_TBL = Pt(12)
LINE = Pt(18)
LINE_TBL = Pt(15)
INDENT = Mm(12.5)


# --------------------------------------------------------------------- helpers
def set_font(run, *, size=SIZE, bold=False, italic=False, name=FONT):
    run.font.name = name
    run.font.size = size
    run.bold = bold
    run.italic = italic
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def para(doc_or_cell, text="", *, align="just", bold=False, size=SIZE,
         line=LINE, indent=INDENT, space_after=0, space_before=0,
         keep_with_next=False, page_break_before=False, style=None):
    p = doc_or_cell.add_paragraph(style=style)
    pf = p.paragraph_format
    pf.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT,
                    "center": WD_ALIGN_PARAGRAPH.CENTER,
                    "right": WD_ALIGN_PARAGRAPH.RIGHT,
                    "just": WD_ALIGN_PARAGRAPH.JUSTIFY}[align]
    pf.first_line_indent = indent
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = line
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.keep_with_next = keep_with_next
    pf.page_break_before = page_break_before
    pf.widow_control = False
    if text:
        r = p.add_run(text)
        set_font(r, size=size, bold=bold)
    return p


def blank(doc, *, size=SIZE, line=LINE):
    return para(doc, "", align="left", indent=Mm(0), size=size, line=line)


def heading1(doc, text, *, first=False, numbered=True):
    """Раздел: ПРОПИСНЫМИ, полужирный, с новой страницы."""
    return para(doc, text.upper(), align="left" if numbered else "center",
                bold=True, indent=INDENT if numbered else Mm(0),
                keep_with_next=True, page_break_before=not first,
                space_after=18)


def heading2(doc, text):
    """Подраздел/пункт: строчными, полужирный, с отступа."""
    return para(doc, text, align="left", bold=True, indent=INDENT,
                keep_with_next=True, space_after=18)


def caption_table(doc, text):
    """Заголовок таблицы: «Таблица N – Название», слева без отступа."""
    return para(doc, text, align="left", indent=Mm(0), size=SIZE,
                line=LINE, keep_with_next=True, space_after=6)


def add_table(doc, rows, widths=None, header_rows=1, font_size=SIZE_TBL):
    n_cols = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=n_cols)
    t.style = doc.styles["Table Grid"]
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    for i, row in enumerate(rows):
        for j in range(n_cols):
            cell = t.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            pf = p.paragraph_format
            pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            pf.line_spacing = LINE_TBL
            pf.space_before = Pt(1)
            pf.space_after = Pt(1)
            pf.first_line_indent = Mm(0)
            pf.alignment = (WD_ALIGN_PARAGRAPH.CENTER if (i < header_rows or j == 0)
                            else WD_ALIGN_PARAGRAPH.LEFT)
            value = row[j] if j < len(row) else ""
            r = p.add_run(value)
            set_font(r, size=font_size, bold=(i < header_rows))
    # не разрывать строки таблицы между страницами
    for row in t.rows:
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
    # повторять шапку на следующей странице
    if header_rows:
        for i in range(header_rows):
            trPr = t.rows[i]._tr.get_or_add_trPr()
            hdr = OxmlElement("w:tblHeader")
            trPr.append(hdr)
    if widths:
        for j, w in enumerate(widths):
            for row in t.rows:
                row.cells[j].width = Mm(w)
    return t


def page_number_footer(section):
    """Номер страницы внизу справа (10 мм от нижнего края)."""
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.text = ""
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.first_line_indent = Mm(0)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(attr), FONT)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "28")
    rpr.append(rfonts)
    rpr.append(sz)
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = "1"
    run.append(t)
    fld.append(run)
    p._p.append(fld)
    return p


def blank_footer(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.text = ""


def setup_section(section, *, numbered=True):
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Mm(30)
    section.right_margin = Mm(15)
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(20)
    section.footer_distance = Mm(10)
    section.header_distance = Mm(10)
    if numbered:
        page_number_footer(section)
    else:
        blank_footer(section)


def new_section(doc, *, numbered=True):
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(s, numbered=numbered)
    return s


# ------------------------------------------------------------------- document
def build(data):
    doc = Document()
    # базовый стиль
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = SIZE
    rpr = st.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)
    st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    st.paragraph_format.line_spacing = LINE
    st.paragraph_format.space_after = Pt(0)

    # ---------------- титульный лист (номер страницы не ставится) ----------
    setup_section(doc.sections[0], numbered=False)
    t = data["title_page"]
    for line in t["head"]:
        para(doc, line, align="center", indent=Mm(0), bold=line.get("bold", False)
             if isinstance(line, dict) else False)
    blank(doc)
    for line in t["faculty"]:
        para(doc, line, align="left", indent=Mm(0))
    blank(doc)
    blank(doc)
    for line in t["approve"]:
        para(doc, line, align="left", indent=Mm(0))
    blank(doc)
    blank(doc)
    for line in t["kind"]:
        para(doc, line, align="center", indent=Mm(0), bold=line in ("ПОЯСНИТЕЛЬНАЯ ЗАПИСКА",))
    blank(doc)
    para(doc, t["topic"], align="center", indent=Mm(0), bold=True)
    blank(doc)
    blank(doc)
    blank(doc)
    for line in t["signatures"]:
        para(doc, line, align="left", indent=Mm(0))
    blank(doc)
    for line in t["bottom"]:
        para(doc, line, align="center", indent=Mm(0))
    # «Минск 2026» прижимаем к низу страницы
    for _ in range(3):
        blank(doc)

    # ---------------- реферат (номер не ставится) --------------------------
    s = new_section(doc, numbered=False)
    heading1(doc, "Реферат", first=True, numbered=False)
    for p in data["referat"]["paras"]:
        para(doc, p)
    para(doc, data["referat"]["keywords"], align="just")

    # ---------------- задание (номер не ставится) --------------------------
    s = new_section(doc, numbered=False)
    heading1(doc, "Задание", first=True, numbered=False)
    for item in data["task"]:
        if item["kind"] == "para":
            para(doc, item["text"])
        elif item["kind"] == "list":
            for line in item["items"]:
                para(doc, line, indent=INDENT)
        elif item["kind"] == "spacer":
            blank(doc)

    # ---------------- содержание ------------------------------------------
    s = new_section(doc, numbered=True)
    heading1(doc, "Содержание", first=True, numbered=False)
    for entry in data["contents"]:
        para(doc, entry, align="left", indent=Mm(0))

    # ---------------- разделы ---------------------------------------------
    body = data["body"]
    for sec in body:
        structural = sec["title"] in ("ВВЕДЕНИЕ", "ЗАКЛЮЧЕНИЕ")
        heading1(doc, sec["title"], numbered=not structural)
        for blk in sec["blocks"]:
            k = blk["kind"]
            if k == "para":
                para(doc, blk["text"])
            elif k == "para_noindent":
                para(doc, blk["text"], indent=Mm(0))
            elif k == "h2":
                heading2(doc, blk["text"])
            elif k == "list":
                for line in blk["items"]:
                    para(doc, line)
            elif k == "table":
                caption_table(doc, blk["caption"])
                add_table(doc, blk["rows"], widths=blk.get("widths"))
                blank(doc, size=Pt(14), line=LINE)
            elif k == "figure":
                # вставка рисунка по центру + подпись
                p = doc.add_paragraph()
                p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.first_line_indent = Mm(0)
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(6)
                run = p.add_run()
                run.add_picture(blk["path"], width=Mm(blk.get("width_mm", 150)))
                para(doc, blk["caption"], align="center", indent=Mm(0))
            elif k == "spacer":
                blank(doc)

    # ---------------- список источников -----------------------------------
    heading1(doc, "Список использованных источников", numbered=False)
    for src in data["sources"]:
        para(doc, src)

    # ---------------- приложения ------------------------------------------
    for app in data["appendices"]:
        heading1(doc, f"Приложение {app['letter']}", numbered=False)
        para(doc, f"({app['status']})", align="center", indent=Mm(0))
        para(doc, app["title"], align="center", indent=Mm(0), bold=True)
        blank(doc)
        if app.get("text"):
            for p in app["text"]:
                para(doc, p)
        if app.get("sheet"):
            # графический документ — отдельным листом А3 (как в образце)
            sec = new_section(doc, numbered=True)
            sec.orientation = WD_ORIENT.LANDSCAPE
            sec.page_width = Mm(420)
            sec.page_height = Mm(297)
            para(doc, "", indent=Mm(0), line=Pt(1))
            p = doc.add_paragraph()
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Mm(0)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            name = os.path.basename(app["sheet"]).rsplit(".", 1)[0] + ".png"
            p.add_run().add_picture(os.path.join(os.path.dirname(app["sheet"]), name), width=Mm(410))
            # назад к А4 для следующего приложения
            sec2 = new_section(doc, numbered=True)
            sec2.orientation = WD_ORIENT.PORTRAIT
            sec2.page_width = Mm(210)
            sec2.page_height = Mm(297)

    # ---------------- ведомость документов --------------------------------
    heading1(doc, "Ведомость документов", numbered=False)
    add_table(doc, data["doc_list"]["rows"], widths=data["doc_list"].get("widths"))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc.save(OUT)
    return OUT


if __name__ == "__main__":
    data = json.load(open(DATA, encoding="utf-8"))
    print("saved:", build(data))
