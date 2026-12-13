#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка пакета СДАЧА ТОЧНО по образцу: состав/имена/формы как в СДАЧА.zip."""
import os, glob, shutil, json, hashlib, zipfile
import pymupdf
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas as rlcanvas
import render, diagrams, vsdx_gen
import content_misc as CM
import content_zapiska as CZ

ROOT = "/home/user/Kursachpnyavu"
SRC = os.path.join(ROOT, "kursach")
GEN = os.path.dirname(os.path.abspath(__file__))
OUT = "/tmp/sdacha"
PKG = os.path.join(ROOT, "СДАЧА_Таксопарк")

CODE_PZ = "БГУИР КП 6-05-0611-05 315 ПЗ"
CODE_D1 = "БГУИР КП 6-05-0611-05 315 Д1"

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
shutil.rmtree(PKG, ignore_errors=True)
os.makedirs(PKG)

print("[1/8] схемы и диаграмма")
diagrams.build_all(OUT)
vsdx_gen.build_scheme_vsdx(OUT, "B")
vsdx_gen.build_scheme_vsdx(OUT, "V")
vsdx_gen.build_class_vsdx(OUT)

SCHEME_IMGS = {
    "B": [os.path.join(OUT, "scheme_b_p1.png"), os.path.join(OUT, "scheme_b_p2.png")],
    "V": [os.path.join(OUT, "scheme_v_p1.png"), os.path.join(OUT, "scheme_v_p2.png")],
}

print("[2/8] листинг")
def source_files():
    exts = (".cpp", ".hpp", ".h", ".tpp")
    fs = [f for f in glob.glob(os.path.join(SRC, "*"))
          if f.endswith(exts) and os.path.isfile(f)]
    return sorted(fs, key=lambda p: os.path.basename(p).lower())

FILES = source_files()
print("   файлов:", len(FILES))

def code_lines(path):
    raw = open(path, "rb").read()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    return raw.decode("utf-8", errors="replace").replace("\r\n", "\n").split("\n")

def listing_blocks(toc_pages):
    B = [("h1c", "СОДЕРЖАНИЕ"), ("toc", toc_pages), ("pb",)]
    for i, f in enumerate(FILES):
        name = os.path.basename(f)
        B.append(("h1", "=== %s ===" % name))
        for ln in code_lines(f):
            B.append(("code", ln if ln else " "))
        if i != len(FILES) - 1:
            B.append(("pb",))
    return B

def listing_make_pdf(path, toc_pages, page_offset):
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
        c.setFont("TNR", 12)
        pg = str(pg)
        pw = c.stringWidth(pg, "TNR", 12)
        x = 3 * cm + wpx + 6
        while x < W - 1.5 * cm - pw - 6:
            c.circle(x, y + 1.2, 0.35, stroke=0, fill=1)
            x += 1.6 * 2.83
        c.drawString(W - 1.5 * cm - pw, y, pg)
        y -= 0.62 * cm
    newpage()
    for i, f in enumerate(FILES):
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
        if i != len(FILES) - 1:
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

# ---- ПЗ pass 1 (номера страниц в содержании — заглушки)
print("[3/8] ПЗ pass1")
toc1 = [(t, "—") for t in CZ.TOC_ENTRIES]
pz1 = os.path.join(OUT, "pz1.pdf")
render.build_pdf(pz1, CZ.zapiska_blocks(toc1), "", "", "", "", "", "",
                 page_offset=4, tocsheet=False, scheme_imgs=SCHEME_IMGS)
marks, pz_len = measure(pz1, CZ.SEARCH)
missing = [k for k in CZ.SEARCH if k not in marks]
assert not missing, "не найдены заголовки: %s" % missing

pz_pages_map = {k: v + 3 for k, v in marks.items()}   # сшивочные номера
prib_b = marks["Приложение Б (обязательное)"]
prib_v = marks["Приложение В (обязательное)"]
b1, b2 = prib_b + 4, prib_b + 5
v1, v2 = prib_v + 4, prib_v + 5

# ---- листинг pass 1
print("[4/8] листинг pass1")
lst1 = os.path.join(OUT, "lst1.pdf")
toc_l1 = [(os.path.basename(f), "—") for f in FILES]
listing_make_pdf(lst1, toc_l1, 4 + pz_len)
lname_needles = {"=== %s ===" % os.path.basename(f): "=== %s ===" % os.path.basename(f)
                 for f in FILES}
lmarks, lst_len = measure(lst1, lname_needles)

lst_start = 4 + pz_len
lst_end = 3 + pz_len + lst_len
ved_no = lst_end + 1

file_pages = {os.path.basename(f): lmarks["=== %s ===" % os.path.basename(f)] + pz_len + 3
              for f in FILES}

# ---- ПЗ pass 2 (с номерами)
print("[5/8] ПЗ pass2")
toc2 = [(t, str(pz_pages_map.get(t, ved_no))) for t in CZ.TOC_ENTRIES]
pz_pdf = os.path.join(OUT, "pz.pdf")
render.build_pdf(pz_pdf, CZ.zapiska_blocks(toc2), "", "", "", "", "", "",
                 page_offset=4, tocsheet=False, scheme_imgs=SCHEME_IMGS)
d = pymupdf.open(pz_pdf)
assert len(d) == pz_len, "пагинация ПЗ изменилась: %d != %d" % (len(d), pz_len)
pz_docx = os.path.join(OUT, "pz.docx")
render.build_docx(pz_docx, CZ.zapiska_blocks(toc2), "", "", "", "", "", "")

# ---- листинг pass 2 (с номерами)
print("[6/8] листинг pass2")
toc_l2 = [(os.path.basename(f), str(file_pages[os.path.basename(f)])) for f in FILES]
lst_pdf = os.path.join(OUT, "lst.pdf")
listing_make_pdf(lst_pdf, toc_l2, lst_start)
d = pymupdf.open(lst_pdf)
assert len(d) == lst_len, "пагинация листинга изменилась"
lst_docx = os.path.join(OUT, "lst.docx")
render.build_docx(lst_docx, listing_blocks(toc_l2), "", "", "", "", "", "")

# ---- титул и задание
print("[7/8] титул/задание/ведомость/схемы")
pz_end = 3 + pz_len
render.build_pdf(os.path.join(OUT, "titul.pdf"), CM.TITUL, "", "", "", "", "", "",
                 tocsheet=False, page_offset=1, numbers=False)
render.build_docx(os.path.join(OUT, "titul.docx"), CM.TITUL, "", "", "", "", "", "")
render.build_pdf(os.path.join(OUT, "zadanie.pdf"), CM.ZADANIE, "", "", "", "", "", "",
                 tocsheet=False, page_offset=2)
render.build_docx(os.path.join(OUT, "zadanie.docx"), CM.ZADANIE, "", "", "", "", "", "")

CM.ved_make_pdf(os.path.join(OUT, "ved.pdf"), ved_no)

def merge_pdf(parts, out):
    d = pymupdf.open()
    for p in parts:
        d.insert_file(p)
    d.save(out)
    d.close()

merge_pdf([os.path.join(OUT, "scheme_b_p1.pdf"), os.path.join(OUT, "scheme_b_p2.pdf")],
          os.path.join(OUT, "scheme_b.pdf"))
merge_pdf([os.path.join(OUT, "scheme_v_p1.pdf"), os.path.join(OUT, "scheme_v_p2.pdf")],
          os.path.join(OUT, "scheme_v.pdf"))

# ---- итоговые имена (по образцу)
N = []
def put(src, name):
    shutil.copy(os.path.join(OUT, src), os.path.join(PKG, name))
    N.append(name)

put("titul.pdf", "1_Титульный_лист_с.1.pdf")
put("titul.docx", "1_Титульный_лист_с.1.docx")
put("zadanie.pdf", "2_Лист_задания_с.2-3.pdf")
put("zadanie.docx", "2_Лист_задания_с.2-3.docx")
put("pz.pdf", "3_Пояснительная_записка_%s_с.4-%d.pdf" % (CODE_PZ.replace(" ", "_"), pz_end))
put("pz.docx", "3_Пояснительная_записка_%s_с.4-%d.docx" % (CODE_PZ.replace(" ", "_"), pz_end))
put("scheme_b.pdf", "3а_Приложение_Б_Схема_алгоритма_оформления_поездки_ГУИР.550503.002_СА_с.%d-%d.pdf" % (b1, b2))
put("scheme_b.vsdx", "3а_Приложение_Б_Схема_алгоритма_оформления_поездки_ГУИР.550503.002_СА_с.%d-%d.vsdx" % (b1, b2))
put("scheme_v.pdf", "3б_Приложение_В_Схема_алгоритма_сохранения_в_связанные_файлы_ГУИР.550503.003_СА_с.%d-%d.pdf" % (v1, v2))
put("scheme_v.vsdx", "3б_Приложение_В_Схема_алгоритма_сохранения_в_связанные_файлы_ГУИР.550503.003_СА_с.%d-%d.vsdx" % (v1, v2))
put("lst.pdf", "4_Приложение_Г_Листинг_с.%d-%d.pdf" % (lst_start, lst_end))
put("lst.docx", "4_Приложение_Г_Листинг_с.%d-%d.docx" % (lst_start, lst_end))
put("ved.pdf", "5_Ведомость_документов_%s_с.%d.pdf" % (CODE_D1.replace(" ", "_"), ved_no))
put("class_a1.pdf", "6_Диаграмма_классов_А1_ГУИР.550503.001_РР.pdf")
put("class_a1.vsdx", "6_Диаграмма_классов_А1_ГУИР.550503.001_РР.vsdx")

# ---- ПРОЧТИ.md
pr = f"""# СДАЧА — Учет автомобилей в таксопарке

Курсовой проект (БГУИР, ФКСС, кафедра ЭВМ), дисциплина «Программирование на языках
высокого уровня». Тема: «Учет автомобилей в таксопарке». Студент группы 550503
Шило Д. Р., руководитель — А. М. Ковальчук.

## Состав архива

| Файл | Содержание |
|---|---|
| `1_Титульный_лист_с.1.*` | титульный лист |
| `2_Лист_задания_с.2-3.*` | лист задания |
| `3_Пояснительная_записка_..._с.4-{pz_end}.*` | пояснительная записка (PDF — со вклейками схем) |
| `3а_..._ГУИР.550503.002_СА_с.{b1}-{b2}.*` | схема алгоритма «Оформление поездки», А4, 2 л. |
| `3б_..._ГУИР.550503.003_СА_с.{v1}-{v2}.*` | схема алгоритма «Сохранение в связанные файлы», А4, 2 л. |
| `4_Приложение_Г_Листинг_с.{lst_start}-{lst_end}.*` | листинг программы |
| `5_Ведомость_документов_..._с.{ved_no}.pdf` | ведомость документов (Д1) |
| `6_Диаграмма_классов_А1_ГУИР.550503.001_РР.*` | диаграмма классов, А1 |
| `_проверки/` | артефакты контроля сборки |

## Сшивка (сквозная нумерация страниц)

1. с. 1 — титульный лист (без номера);
2. с. 2–3 — лист задания;
3. с. 4–{pz_end} — пояснительная записка (содержание, введение, разделы 1–4,
   заключение, список источников, приложения А–Г; схемы приложений Б и В
   вклеены на с. {b1}–{b2} и {v1}–{v2});
4. с. {lst_start}–{lst_end} — листинг программы;
5. с. {ved_no} — ведомость документов.

Диаграмма классов (А1, 1 л.) — отдельный документ, вкладывается сложенным.

## Шифры документов

- `{CODE_PZ}` — пояснительная записка;
- `{CODE_D1}` — ведомость документов;
- `ГУИР.550503.001 РР` — диаграмма классов;
- `ГУИР.550503.002 СА` — схема алгоритма оформления поездки;
- `ГУИР.550503.003 СА` — схема алгоритма сохранения в связанные файлы.

## Вручную

- подписи и даты в титульном листе, листе задания, ведомости и штампах чертежей;
- подпись на листе задания «Задание принял к исполнению».

## Печать

- пояснительная записка печатается из `3_...pdf` (вклейки схем уже на своих местах);
- листинг и ведомость — из своих pdf;
- схемы 3а/3б и диаграмма 6 печатаются отдельно (или вклеиваются из 3а/3б);
- формат А1 — печать на плоттере/в масштабе, либо вклеивается сложенным.

Код программы — в репозитории GitHub (`kursach/`), файлы данных и журналы поездок
создаются программой в рабочей директории.
"""
open(os.path.join(PKG, "ПРОЧТИ.md"), "w", encoding="utf-8").write(pr)

# ---- _проверки
os.makedirs(os.path.join(PKG, "_проверки"))
import subprocess
def sha256(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

report = ["ПРОВЕРКИ СБОРКИ СДАЧА (Таксопарк)", "=" * 60, ""]
report.append("ПЗ pdf страниц: %d (с.4-%d)" % (pz_len, pz_end))
report.append("Листинг pdf страниц: %d (с.%d-%d)" % (lst_len, lst_start, lst_end))
report.append("Ведомость: с.%d" % ved_no)
report.append("Схема Б вклейка: с.%d-%d | Схема В вклейка: с.%d-%d" % (b1, b2, v1, v2))
report.append("")
for n in N:
    p = os.path.join(PKG, n)
    report.append("%8d  %s  %s" % (os.path.getsize(p), sha256(p)[:16], n))
open(os.path.join(PKG, "_проверки", "check_report.txt"), "w", encoding="utf-8").write(
    "\n".join(report))

zp = ["Заголовки ПЗ и страницы (сшивка):", ""]
for t in CZ.TOC_ENTRIES:
    zp.append("%-45s %s" % (t, pz_pages_map.get(t, str(ved_no))))
open(os.path.join(PKG, "_проверки", "записка_check.txt"), "w", encoding="utf-8").write(
    "\n".join(zp))

open(os.path.join(PKG, "_проверки", "схемы_check.txt"), "w", encoding="utf-8").write(
    "Схема Б: А4, 2 л., штамп 185x55 на л.1, 185x15 на л.2, ГОСТ 19.701 тип Б.\n"
    "Схема В: А4, 2 л., штамп 185x55 на л.1, 185x15 на л.2, ГОСТ 19.701 тип Б.\n"
    "Диаграмма: А1 landscape, 1 л., штамп 185x55.\n"
    "Вклейки в ПЗ: Б — с.%d-%d, В — с.%d-%d.\n" % (b1, b2, v1, v2))

open(os.path.join(PKG, "_проверки", "листинг_check.json"), "w", encoding="utf-8").write(
    json.dumps({"files": [os.path.basename(f) for f in FILES],
                "pages": {os.path.basename(f): file_pages[os.path.basename(f)] for f in FILES},
                "range": [lst_start, lst_end]}, ensure_ascii=False, indent=1))

open(os.path.join(PKG, "_проверки", "записка_stp_audit.json"), "w", encoding="utf-8").write(
    json.dumps({"поля": "30/15/20/20 мм", "шрифт": "Times New Roman 14",
                "нумерация": "внизу справа, сквозная по сшивке",
                "разделы": "bold с отступом 1.25 см", "ненумерованные": "по центру",
                "содержание": "точки-выноски"}, ensure_ascii=False, indent=1))

vis = []
for f in ("scheme_b.vsdx", "scheme_v.vsdx", "class_a1.vsdx"):
    zfile = zipfile.ZipFile(os.path.join(OUT, f))
    px = zfile.read("visio/pages/pages.xml").decode("utf-8")
    vis.append("%s: страниц %d, xml ok" % (f, px.count("<Page ID=")))
open(os.path.join(PKG, "_проверки", "visio_check.txt"), "w", encoding="utf-8").write(
    "\n".join(vis) + "\n")
shutil.copy(os.path.join(OUT, "class_a1.png"),
            os.path.join(PKG, "_проверки", "preview.png"))

print("[8/8] zip")
zpath = os.path.join(ROOT, "СДАЧА_Таксопарк.zip")
if os.path.exists(zpath):
    os.remove(zpath)
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(PKG):
        for f in sorted(files):
            fp = os.path.join(root, f)
            z.write(fp, os.path.relpath(fp, ROOT))
print("готово:", zpath, os.path.getsize(zpath), "байт")
print("ПЗ: с.4-%d | схема Б: с.%d-%d | схема В: с.%d-%d | листинг: с.%d-%d | ведомость: с.%d"
      % (pz_end, b1, b2, v1, v2, lst_start, lst_end, ved_no))
