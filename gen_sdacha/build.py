# -*- coding: utf-8 -*-
"""Сборка пакета СДАЧИ по СТП 01-2024."""
import os, sys, shutil, zipfile, hashlib, subprocess

sys.path.insert(0, "/tmp/gen")
import render
from render import render_pdf, render_docx
import content_zapiska
import content_misc
import diagrams

OUT = "/tmp/gen/out"
PKG = "/home/user/Kursachpnyavu/СДАЧА_Таксопарк"
ZIP_PATH = "/home/user/Kursachpnyavu/СДАЧА_Таксопарк.zip"
os.makedirs(OUT, exist_ok=True)

GROEP = "550503"

SCHEME_IMGS = {
    "A": [("class_diagram.png", "6_Диаграмма_классов")],
    "B": [("scheme_b.png", "3а_Приложение_Б_Схема_алгоритма_оформления_поездки")],
    "V": [("scheme_v.png", "3а_Приложение_В_Схема_алгоритма_сохранения_в_связанные_файлы")],
}

TOC = [
    ("РЕФЕРАТ", "Реферат"),
    ("ВВЕДЕНИЕ", "vvedenie"),
    ("1 ОБЗОР ЛИТЕРАТУРЫ", "glava1"),
    ("2 ФУНКЦИОНАЛЬНОЕ ПРОЕКТИРОВАНИЕ", "glava2"),
    ("3 РАЗРАБОТКА ПРОГРАММНЫХ МОДУЛЕЙ", "glava3"),
    ("4 РЕЗУЛЬТАТЫ РАБОТЫ ПРОГРАММЫ", "glava4"),
    ("ЗАКЛЮЧЕНИЕ", "zakluchenie"),
    ("СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", "istochniki"),
    ("ПРИЛОЖЕНИЕ А", "prilA"),
    ("ПРИЛОЖЕНИЕ Б", "prilB"),
    ("ПРИЛОЖЕНИЕ В", "prilV"),
    ("ПРИЛОЖЕНИЕ Г", "prilG"),
    ("ВЕДОМОСТЬ ДОКУМЕНТОВ", "vedomost"),
]

state = {"toc_pages": {}, "pz_pages": 0}


def preprocess(blocks):
    out = []
    for b in blocks:
        if b[0] == "toc":
            rows = [[name, str(state["toc_pages"].get(label, ""))] for name, label in TOC]
            out.append(("table", rows, [15.5, 1.0], False))
        elif b[0] == "tocref":
            out.append(("p", b[1].replace("{NN}", str(state["toc_pages"].get(b[2], 0)))))
        elif b[0] == "schemes":
            for img, _t in SCHEME_IMGS.get(b[1], []):
                out.append(("imgpage", os.path.join(OUT, img)))
        elif b[0] == "vedomost":
            out.extend(content_misc.build_vedomost_blocks(state.get("pz_pages") or 0))
        elif b[0] == "p":
            out.append(("p", b[1].replace("{PZPAGES}", str(state.get("pz_pages") or 0))))
        else:
            out.append(b)
    return out


def render_pdf_passes(path, blocks, offset):
    """Проход 1: номера страниц содержания пустые; проход 2 — по меткам."""
    bl = preprocess(blocks)
    marks = render_pdf(bl, path, page_offset=offset)
    off = offset or 0
    state["toc_pages"] = {lab: (marks.get(lab, 0) + off) for _n, lab in TOC}
    bl = preprocess(blocks)
    marks = render_pdf(bl, path, page_offset=offset)
    state["toc_pages"] = {lab: (marks.get(lab, 0) + off) for _n, lab in TOC}
    return dict(state["toc_pages"])


def text_listing_blocks(txt_path):
    data = open(txt_path, "rb").read().replace(b"\r\n", b"\n").decode("utf-8")
    blocks = [("center", "ОГЛАВЛЕНИЕ ЛИСТИНГА", True, 13)]
    files = []
    for line in data.split("\n"):
        if line.startswith("===="):
            files.append(line.strip("= ").strip())
    for i, f in enumerate(files, 1):
        blocks.append(("p", "%d. %s" % (i, f)))
    cur = None
    for line in data.split("\n"):
        if line.startswith("===="):
            name = line.strip("= ").strip()
            blocks.append(("pb",))
            blocks.append(("center", "[%s]" % name, True, 11))
            cur = name
        elif cur is not None:
            blocks.append(("code", line, 8))
    return blocks


def main():
    for f in os.listdir(OUT):
        os.remove(os.path.join(OUT, f))
    diagrams.build_all(OUT)
    subprocess.run(["python3", "/tmp/gen/vsdx_gen.py"], check=True)

    title = content_zapiska.TITUL
    zadanie = content_misc.ZADANIE
    zapiska = (content_zapiska.REFERAT + [("pb",)] + content_zapiska.zapiska_blocks() +
               [("pb",), ("h2", "ВЕДОМОСТЬ ДОКУМЕНТОВ", "vedomost"), ("vedomost",)])

    # ---- PDF проход 1: узнаем K
    render_pdf_passes(os.path.join(OUT, "1_Титульный_лист.pdf"), title, None)
    render_pdf_passes(os.path.join(OUT, "2_Лист_задания.pdf"), zadanie, 1)
    import pymupdf
    z2 = pymupdf.open(os.path.join(OUT, "2_Лист_задания.pdf"))
    kz = z2.page_count
    z2.close()
    render_pdf_passes(os.path.join(OUT, "2_Лист_задания.pdf"), zadanie, 1)
    render_pdf_passes(os.path.join(OUT, "3_Пояснительная_записка.pdf"), zapiska, 1 + kz)
    import pymupdf
    pz = pymupdf.open(os.path.join(OUT, "3_Пояснительная_записка.pdf"))
    K = pz.page_count
    z2 = pymupdf.open(os.path.join(OUT, "2_Лист_задания.pdf"))
    kz = z2.page_count
    state["pz_pages"] = K
    print("pages: задание=%d, ПЗ=%d (с.4-%d)" % (kz, K, 3 + K))

    # ---- PDF записки (ведомость знает K)
    pages = render_pdf_passes(os.path.join(OUT, "3_Пояснительная_записка.pdf"), zapiska, 1 + kz)
    print("метки:", {k: v for k, v in pages.items()})

    # ---- DOCX
    render_docx(preprocess(title), os.path.join(OUT, "1_Титульный_лист.docx"))
    render_docx(preprocess(zadanie), os.path.join(OUT, "2_Лист_задания.docx"))
    pzname = "3_Пояснительная_записка_БГУИР_КП_6-05-0611-05_315_ПЗ_с.%d-%d" % (2 + 1, 2 + K)
    render_docx(preprocess(zapiska), os.path.join(OUT, pzname + ".docx"))

    # ---- Листинг
    src_dir = "/home/user/Kursachpnyavu/kursach"
    listing_txt = os.path.join(OUT, "4_Листинг_программы.txt")
    with open(listing_txt, "wb") as w:
        for fn in sorted(os.listdir(src_dir)):
            if fn.endswith((".cpp", ".h")):
                w.write(("==================== %s ====================\n" % fn).encode("utf-8"))
                w.write(open(os.path.join(src_dir, fn), "rb").read().replace(b"\r\n", b"\n"))
                w.write(b"\n")
    lb = text_listing_blocks(listing_txt)
    ls0, ls1 = 2 + K + 1, 0
    render_docx(lb, os.path.join(OUT, "4_Листинг_программы.docx"))
    render_pdf(lb, os.path.join(OUT, "4_Листинг_программы.pdf"), page_offset=0)

    import pymupdf as _pm
    _l = _pm.open(os.path.join(OUT, "4_Листинг_программы.pdf"))
    ls1 = ls0 + _l.page_count - 1
    _l.close()
    os.rename(os.path.join(OUT, "4_Листинг_программы.docx"),
              os.path.join(OUT, "4_Листинг_программы_с.%d-%d.docx" % (ls0, ls1)))
    os.rename(os.path.join(OUT, "4_Листинг_программы.pdf"),
              os.path.join(OUT, "4_Листинг_программы_с.%d-%d.pdf" % (ls0, ls1)))
    os.rename(listing_txt,
              os.path.join(OUT, "4_Листинг_программы_с.%d-%d.txt" % (ls0, ls1)))

    # ---- Отдельная ведомость
    vb = [("center", "БЕЛОРУССКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ", False, 12),
          ("center", "ИНФОРМАТИКИ И РАДИОЭЛЕКТРОНИКИ", False, 12),
          ("center", "Кафедра электронных вычислительных машин", False, 12),
          ("spacer",), ("h2", "ВЕДОМОСТЬ ДОКУМЕНТОВ", "Ведомость")] + \
         content_misc.build_vedomost_blocks(K)
    render_docx(vb, os.path.join(OUT, "7_Ведомость_документов_БГУИР_КП_6-05-0611-05_315_Д1.docx"))

    os.rename(os.path.join(OUT, "3_Пояснительная_записка.pdf"),
              os.path.join(OUT, pzname + ".pdf"))

    # ---- Страницы вклеек: заголовок приложения + 1
    ranges = {
        "class": (pages.get("prilA", 0) + 1, pages.get("prilA", 0) + 1),
        "B": (pages.get("prilB", 0) + 1, pages.get("prilB", 0) + 1),
        "V": (pages.get("prilV", 0) + 1, pages.get("prilV", 0) + 1),
    }
    print("ranges:", ranges)

    # ---- Копии с именами
    def cp(src, name):
        shutil.copy(src, os.path.join(OUT, name))
    tag_b, tag_v, tag_c = "ГУИР.550503.002_СА", "ГУИР.550503.003_СА", "ГУИР.550503.001_РР"
    a, b = ranges["B"]
    base = "5_Приложение_Б_Схема_алгоритма_оформления_поездки_%s_с.%d-%d" % (tag_b, a, b)
    cp(os.path.join(OUT, "scheme_b.pdf"), base + ".pdf")
    cp(os.path.join(OUT, "scheme_b.png"), base + ".png")
    cp("/tmp/gen/out/3а_Схема_алгоритма_оформления_поездки.vsdx", base + ".vsdx")
    a, b = ranges["V"]
    base = "5_Приложение_В_Схема_алгоритма_сохранения_в_связанные_файлы_%s_с.%d-%d" % (tag_v, a, b)
    cp(os.path.join(OUT, "scheme_v.pdf"), base + ".pdf")
    cp(os.path.join(OUT, "scheme_v.png"), base + ".png")
    cp("/tmp/gen/out/3б_Схема_алгоритма_сохранения_в_связанные_файлы.vsdx", base + ".vsdx")
    a, b = ranges["class"]
    base = "6_Диаграмма_классов_%s_с.%d-%d" % (tag_c, a, b)
    cp(os.path.join(OUT, "class_diagram.pdf"), base + ".pdf")
    cp(os.path.join(OUT, "class_diagram.png"), base + ".png")
    cp("/tmp/gen/out/6_Диаграмма_классов.vsdx", base + ".vsdx")
    for junk in ("3а_Схема_алгоритма_оформления_поездки.vsdx",
                 "3б_Схема_алгоритма_сохранения_в_связанные_файлы.vsdx",
                 "6_Диаграмма_классов.vsdx"):
        p = os.path.join(OUT, junk)
        if os.path.exists(p):
            os.remove(p)

    # ---- ПРОЧТИ.md
    readme = """# СДАЧА — «Учет автомобилей в таксопарке» (Шило Д. Р., гр. %s)

Оформлено по СТП 01-2024 (БГУИР): поля 20/30/15/20 мм, Times New Roman 14 пт,
межстрочный интервал 18 пт, номера страниц внизу справа; чертежи — формата А3
с рамкой и основной надписью (ЕСПД, рис. 3.1 СТП).

## Состав

| Файл | Что это | Формат |
|---|---|---|
| `1_Титульный_лист` | титул по Приложению В СТП («К защите допустить: Ковальчук А. М.») | docx/pdf |
| `2_Лист_задания` | лист задания (с.2) | docx/pdf |
| `3_Пояснительная_записка_БГУИР_КП_6-05-0611-05_315_ПЗ_с.3-%d` | ПЗ (с.3–%d): реферат, содержание, введение, 4 раздела, заключение, список источников, приложения А–Л, ведомость документов | docx/pdf |
| `4_Листинг_программы_с.%d-%d` | листинг с оглавлением (с.%d–%d) | docx/pdf/txt |
| `5_Приложение_Б_…_%s` | схема алгоритма оформления поездки (с.%d) | pdf/png/**vsdx** |
| `5_Приложение_В_…_%s` | схема алгоритма сохранения данных в связанные файлы (с.%d) | pdf/png/**vsdx** |
| `6_Диаграмма_классов_%s` | диаграмма классов (с.%d) | pdf/png/**vsdx** |
| `7_Ведомость_документов_БГУИР_КП_6-05-0611-05_315_Д1` | ведомость документов (Приложение Д СТП) | docx |

Все три чертежа — одностраничные листы формата А3 («Лист —», «Листов 1», литера «Т»),
основная надпись по рис. 3.1 СТП: шифры `ГУИР.550503.001 РР`, `ГУИР.550503.002 СА`,
`ГУИР.550503.003 СА`, графа «ЭВМ, гр. 550503».
**VSDX** — редактируемые чертежи, собранные из вашего шаблона `Рамка_Структурная_А3 (1).vsdx`;
**PDF/PNG** — печатные и растровые копии тех же листов для вклейки в записку.

## Программа

Исходники: `kursach/` (или готовый `Таксопарк.zip`). Сборка: `g++ -std=c++20` по всем `.cpp`.
Данные пишутся в `taxi.dat`, `taxi.idx`, `taxi.txt`, `trips.dat`, `trips.txt`.
""" % (GROEP, 2 + K, 2 + K, ls0, ls1, ls0, ls1,
       tag_b, ranges["B"][0], tag_v, ranges["V"][0], tag_c, ranges["class"][0])
    open(os.path.join(OUT, "ПРОЧТИ.md"), "w", encoding="utf-8").write(readme)

    # ---- Пакет + zip
    if os.path.isdir(PKG):
        shutil.rmtree(PKG)
    os.makedirs(PKG)
    keep = [f for f in os.listdir(OUT)
            if f.endswith((".pdf", ".docx", ".txt", ".vsdx", ".md"))
            and not f.startswith(("scheme_", "class_"))
            or f.endswith(".png") and f.startswith(("5_", "6_"))]
    for f in sorted(set(keep)):
        shutil.copy(os.path.join(OUT, f), os.path.join(PKG, f))
    if os.path.exists(ZIP_PATH):
        os.remove(ZIP_PATH)
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(PKG)):
            z.write(os.path.join(PKG, f), f)
    h = hashlib.sha256(open(ZIP_PATH, "rb").read()).hexdigest()
    print("zip:", os.path.getsize(ZIP_PATH), h)
    for f in sorted(os.listdir(PKG)):
        print(" ", f)


if __name__ == "__main__":
    main()
