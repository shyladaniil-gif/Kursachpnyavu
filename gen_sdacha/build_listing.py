#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Пересборка листингов СДАЧА из текущих исходников kursach/.

Два документа, как в пакете СДАЧА:
- 4_Листинг_программы_с.34-N.{txt,docx,pdf} — «ОГЛАВЛЕНИЕ ЛИСТИНГА» +
  секции [имя.файла], main.cpp последним (как было в образце);
- 4_Приложение_Г_Листинг_с.27-M.{docx,pdf} — СОДЕРЖАНИЕ с номерами страниц
  (двухпроходная сборка, как в build.py) + секции «=== имя.файла ===».

Старые файлы листингов в СДАЧА_Таксопарк/ заменяются новыми; имена с
диапазонами страниц пересчитываются по фактической пагинации.
"""
import os
import glob
import json

import pymupdf
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas as rlcanvas

import render  # регистрирует шрифты TNR/MONO; даёт build_docx

ROOT = "/home/user/Kursachpnyavu"
SRC = os.path.join(ROOT, "kursach")
GEN = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(ROOT, "СДАЧА_Таксопарк")
OUT = "/tmp/listing"

os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- исходники

def source_files():
    exts = (".cpp", ".hpp", ".h", ".tpp")
    fs = [f for f in glob.glob(os.path.join(SRC, "*"))
          if f.endswith(exts) and os.path.isfile(f)]
    return fs


def code_lines(path):
    raw = open(path, "rb").read()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    return raw.decode("utf-8", errors="replace").replace("\r\n", "\n").split("\n")


FILES_ALL = source_files()
# вариант A: по имени (регистр), main.cpp последним
FILES_A = sorted(FILES_ALL, key=lambda p: os.path.basename(p))
FILES_A = [f for f in FILES_A if os.path.basename(f) != "main.cpp"] + \
          [f for f in FILES_A if os.path.basename(f) == "main.cpp"]
# вариант B: без учёта регистра (как source_files() в build.py)
FILES_B = sorted(FILES_ALL, key=lambda p: os.path.basename(p).lower())

print("файлов: A=%d B=%d" % (len(FILES_A), len(FILES_B)))


# ------------------------------------------------- вариант A: txt/docx/pdf

def listing_a_txt(path):
    out = []
    for f in FILES_A:
        out.append("==================== %s ====================" % os.path.basename(f))
        out.extend(code_lines(f))
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")


def listing_a_docx(path):
    from docx import Document
    from docx.shared import Pt, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    d = Document()
    s = d.sections[0]
    s.left_margin = Cm(3.0)
    s.right_margin = Cm(1.5)
    s.top_margin = Cm(2.0)
    s.bottom_margin = Cm(2.0)

    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("ОГЛАВЛЕНИЕ ЛИСТИНГА")
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.bold = True

    for i, f in enumerate(FILES_A, 1):
        p = d.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run("%d. %s" % (i, os.path.basename(f)))
        r.font.name = "Times New Roman"
        r.font.size = Pt(14)

    for f in FILES_A:
        d.add_page_break()
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run("[%s]" % os.path.basename(f))
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
        r.bold = True
        for ln in code_lines(f):
            p = d.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(ln if ln else " ")
            r.font.name = "Courier New"
            r.font.size = Pt(8)
    d.save(path)


def listing_a_pdf(path):
    W, H = A4
    c = rlcanvas.Canvas(path, pagesize=A4)
    state = {"n": 1}

    def footer():
        c.setFont("TNR", 14)
        c.drawRightString(W - 1.5 * cm, 1.0 * cm, str(state["n"]))

    def newpage():
        footer()
        c.showPage()
        state["n"] += 1

    # оглавление
    c.setFont("TNR-B", 13)
    c.drawCentredString((3 * cm + W - 1.5 * cm) / 2, H - 2.2 * cm, "ОГЛАВЛЕНИЕ ЛИСТИНГА")
    y = H - 3.2 * cm
    for i, f in enumerate(FILES_A, 1):
        c.setFont("TNR", 14)
        c.drawString(3 * cm, y, "%d. %s" % (i, os.path.basename(f)))
        y -= 0.62 * cm
    newpage()

    # формат образца: 74 строки кода на страницу, каждый файл с новой страницы
    LEAD = 10.12
    for f in FILES_A:
        name = os.path.basename(f)
        c.setFont("TNR-B", 11)
        c.drawCentredString((3 * cm + W - 1.5 * cm) / 2, H - 2.2 * cm, "[%s]" % name)
        y = H - 2.9 * cm
        for ln in code_lines(f):
            if y < 1.3 * cm:
                newpage()
                y = H - 2.3 * cm
            c.setFont("MONO", 8.2)
            c.drawString(3 * cm, y, ln.replace("\t", "    ")[:130])
            y -= LEAD
        newpage()
    c.save()


# ------------------------- вариант B: двухпроходная сборка (как в build.py)

def listing_b_blocks(toc_pages):
    B = [("h1c", "СОДЕРЖАНИЕ"), ("toc", toc_pages), ("pb",)]
    for i, f in enumerate(FILES_B):
        name = os.path.basename(f)
        B.append(("h1", "=== %s ===" % name))
        for ln in code_lines(f):
            B.append(("code", ln if ln else " "))
        if i != len(FILES_B) - 1:
            B.append(("pb",))
    return B


def listing_b_pdf(path, toc_pages, page_offset):
    W, H = A4
    c = rlcanvas.Canvas(path, pagesize=A4)
    state = {"n": page_offset}

    def footer():
        c.setFont("TNR", 14)
        c.drawRightString(W - 1.5 * cm, 1.0 * cm, str(state["n"]))

    def newpage():
        footer()
        c.showPage()
        state["n"] += 1

    c.setFont("TNR", 14)
    c.drawCentredString(W / 2, H - 2.2 * cm, "СОДЕРЖАНИЕ")
    y = H - 3.2 * cm
    for name, pg in toc_pages:
        c.setFont("TNR", 12)
        c.drawString(3 * cm, y, "%s" % name)
        wpx = c.stringWidth(name, "TNR", 12)
        pg = str(pg)
        pw = c.stringWidth(pg, "TNR", 12)
        x = 3 * cm + wpx + 6
        while x < W - 1.5 * cm - pw - 6:
            c.circle(x, y + 1.2, 0.35, stroke=0, fill=1)
            x += 1.6 * 2.83
        c.drawString(W - 1.5 * cm - pw, y, pg)
        y -= 0.62 * cm
    newpage()
    for i, f in enumerate(FILES_B):
        name = os.path.basename(f)
        c.setFont("TNR-B", 13)
        c.drawString(3 * cm, y, "=== %s ===" % name)
        y -= 0.62 * cm
        for ln in code_lines(f):
            if y < 2.2 * cm:
                newpage()
                y = H - 2.2 * cm
            c.setFont("MONO", 8.2)
            c.drawString(3 * cm, y, ln.replace("\t", "    ")[:130])
            y -= 0.40 * cm
        if i != len(FILES_B) - 1:
            if y < 2.2 * cm:
                newpage()
                y = H - 2.2 * cm
            y -= 0.5 * cm
    footer()
    c.showPage()
    c.save()


def measure(pdf_path, needles, skip=1):
    d = pymupdf.open(pdf_path)
    out = {}
    for key, needle in needles.items():
        for i in range(skip, len(d)):
            if d[i].search_for(needle):
                out[key] = i + 1
                break
    return out, len(d)


# ----------------------------------------------------------------- сборка

print("[1/4] вариант A (txt/docx/pdf)")
a_txt = os.path.join(OUT, "listing_a.txt")
a_docx = os.path.join(OUT, "listing_a.docx")
a_pdf = os.path.join(OUT, "listing_a.pdf")
listing_a_txt(a_txt)
listing_a_docx(a_docx)
listing_a_pdf(a_pdf)
d = pymupdf.open(a_pdf)
len_a = len(d)
print("   A страниц:", len_a)

print("[2/4] вариант B pass1")
b_start = 27  # сшивка: ПЗ с.4-26, листинг с.27
toc_b1 = [(os.path.basename(f), "—") for f in FILES_B]
b1 = os.path.join(OUT, "listing_b1.pdf")
listing_b_pdf(b1, toc_b1, b_start)
needles = {"=== %s ===" % os.path.basename(f): "=== %s ===" % os.path.basename(f)
           for f in FILES_B}
bmarks, len_b = measure(b1, needles)
missing = [n for n in needles if n not in bmarks]
assert not missing, "не найдены секции: %s" % missing
print("   B страниц:", len_b)

print("[3/4] вариант B pass2 (номера страниц)")
toc_b2 = [(os.path.basename(f), str(bmarks["=== %s ===" % os.path.basename(f)] + b_start - 1))
          for f in FILES_B]
b_pdf = os.path.join(OUT, "listing_b.pdf")
listing_b_pdf(b_pdf, toc_b2, b_start)
d = pymupdf.open(b_pdf)
assert len(d) == len_b, "пагинация B изменилась: %d != %d" % (len(d), len_b)
b_docx = os.path.join(OUT, "listing_b.docx")
render.build_docx(b_docx, listing_b_blocks(toc_b2), "", "", "", "", "", "")

print("[4/4] установка в СДАЧА_Таксопарк/")
name_a = "4_Листинг_программы_с.34-%d" % (33 + len_a)
name_b = "4_Приложение_Г_Листинг_с.27-%d" % (26 + len_b)

for fn in os.listdir(PKG):
    if fn.startswith("4_Листинг_программы") or fn.startswith("4_Приложение_Г_Листинг"):
        os.remove(os.path.join(PKG, fn))
        print("   удалён старый:", fn)

import shutil
shutil.copy(a_txt, os.path.join(PKG, name_a + ".txt"))
shutil.copy(a_docx, os.path.join(PKG, name_a + ".docx"))
shutil.copy(a_pdf, os.path.join(PKG, name_a + ".pdf"))
shutil.copy(b_docx, os.path.join(PKG, name_b + ".docx"))
shutil.copy(b_pdf, os.path.join(PKG, name_b + ".pdf"))

info = {
    "variant_A": {"name": name_a, "pages": len_a, "files": [os.path.basename(f) for f in FILES_A]},
    "variant_B": {"name": name_b, "pages": len_b,
                  "range": [b_start, 26 + len_b],
                  "file_pages": {os.path.basename(f): bmarks["=== %s ===" % os.path.basename(f)] + b_start - 1
                                 for f in FILES_B}},
}
open(os.path.join(OUT, "listing_info.json"), "w", encoding="utf-8").write(
    json.dumps(info, ensure_ascii=False, indent=1))

print("готово:")
print("   %s.{txt,docx,pdf}  (%d стр., с.34-%d)" % (name_a, len_a, 33 + len_a))
print("   %s.{docx,pdf}  (%d стр., с.27-%d)" % (name_b, len_b, 26 + len_b))
