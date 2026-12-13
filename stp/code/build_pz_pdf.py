#!/usr/bin/env python3
"""Генерация пояснительной записки в Typst (PDF) строго по СТП 01-2024.

Вёрстка (п. 2.1.1 и приложение Л СТП):
  A4, поля 30/15/20/20 мм; Tinos 14 пт (метрический аналог Times New Roman);
  интервал ровно 18 пт; абзацный отступ 12,5 мм; выравнивание по ширине;
  номер страницы — внизу справа, 10 мм от нижнего края; на титуле, реферате
  и задании номер не проставляется, но страницы учитываются;
  раздел — с новой страницы, ПРОПИСНЫМИ полужирным, слева с отступа;
  подраздел — полужирный, с отступа; ненумерованные разделы — по центру;
  между заголовком и текстом — пробельная строка; подпись таблицы — слева
  без отступа, в таблице 12 пт / 15 пт; приложения — каждое с новой страницы.
"""
import json
import re, os

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(HERE, "content.json")
OUT_DIR = os.path.abspath(os.path.join(HERE, "..", "out"))
OUT = os.path.join(OUT_DIR, "pz.typ")

data = json.load(open(CONTENT, encoding="utf-8"))


def esc(s):
    out = []
    for ch in s:
        if ch in "\\#$*_`<>@~":
            out.append("\\" + ch)
        elif ch == "/":
            out.append("\\/")
        else:
            out.append(ch)
    res = "".join(out)
    # строка, начинающаяся с «1.» / «-», была бы воспринята как список
    res = re.sub(r"^(\d+)\.", r"\1\.", res)
    if res.startswith("- ") or res.startswith("+ "):
        res = "\\" + res
    return res


def tstr(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


L = []
A = L.append
A('// Пояснительная записка по СТП 01-2024 — сгенерировано build_pz_pdf.py')
A('#import "/stp/gost_pz.typ": *')
A('')
A('#show: pz')
A('#show outline.entry: _toc-entry')
A('')
A('// ---------------- титульный лист (номер не ставится) ----------------')
A('#page(footer: none)[')
A('  #set par(first-line-indent: 0mm, justify: false, spacing: 10pt)')
t = data["title_page"]
for line in t["head"]:
    A(f'  #align(center)[{esc(line)}]')
A('  #v(10pt)')
for line in t["faculty"]:
    A(f'  {esc(line)} \\')
A('  #v(20pt)')
# «К защите допустить» — блок справа, как в образце
A('  #align(right)[#block(inset: 0pt, {')
for line in t["approve"]:
    A(f'    par(first-line-indent: 0mm, justify: false)[{esc(line)}]')
A('  })]')
A('  #v(60pt)')
for line in t["kind"]:
    if line == "ПОЯСНИТЕЛЬНАЯ ЗАПИСКА":
        A(f'  #align(center)[#text(weight: "bold")[{esc(line)}]]')
    else:
        A(f'  #align(center)[{esc(line)}]')
A('  #v(8pt)')
A(f'  #align(center)[#text(weight: "bold", size: 15pt)[{esc(t["topic"])}]]')
A('  #v(8pt)')
A(f'  #align(center)[{esc(t["bottom"][0])}]')
A('  #v(70pt)')
# подписи — таблицей: должность, линия, фамилия
for line in t["signatures"]:
    role, _, name = line.partition("______________")
    A('  #grid(columns: (55mm, 1fr, 55mm), align: (left, center, right), '
      f'[{esc(role.strip())}], [#v(2mm) #box(width: 45mm, stroke: (bottom: 0.5pt + black))], [{esc(name.strip())}])')
A('  #v(70pt)')
for line in t["bottom"][1:]:
    A(f'  #align(center)[{esc(line)}]')
A(']')
A('')

# ---------------- реферат ----------------
A('// ---------------- реферат ----------------')
A('#pagebreak()')
A('#center-section("РЕФЕРАТ")')
for p in [data["referat"]["head"]] + data["referat"]["paras"] + [data["referat"]["keywords"]]:
    A(f'#par[{esc(p)}]')
A('')

# ---------------- задание ----------------
A('// ---------------- задание ----------------')
A('#pagebreak()')
A('#center-section("ЗАДАНИЕ")')
for item in data["task"]:
    if item["kind"] == "para":
        A(f'#par[{esc(item["text"])}]')
    elif item["kind"] == "list":
        for line in item["items"]:
            A(f'#par(first-line-indent: 0mm)[{esc(line)}]')
    elif item["kind"] == "spacer":
        A('#par[]')
A('')

# ---------------- содержание ----------------
A('// ---------------- содержание ----------------')
A('#pagebreak()')
A('#toc()')
A('')

# ---------------- основной текст ----------------
A('// ---------------- основной текст ----------------')
for sec in data["body"]:
    if sec["title"].isupper():
        if sec["title"] in ("ВВЕДЕНИЕ", "ЗАКЛЮЧЕНИЕ"):
            # структурные элементы — по центру, как в образце
            A(f'#center-section({tstr(sec["title"])})')
        else:
            A(f'#section({tstr(sec["title"])})')
    for blk in sec["blocks"]:
        k = blk["kind"]
        if k == "para":
            A(f'#par[{esc(blk["text"])}]')
        elif k == "para_noindent":
            A(f'#par(first-line-indent: 0mm)[{esc(blk["text"])}]')
        elif k == "h2":
            A(f'#subsection({tstr(blk["text"])})')
        elif k == "table":
            A(f'#table-caption[{esc(blk["caption"])}]')
            rows = blk["rows"]
            ncol = max(len(r) for r in rows)
            A('#data-table(')
            A(f'  ({", ".join(["1fr"] * ncol)}),')
            A('  (')
            for r in rows:
                cells = ", ".join(f'[{esc(c)}]' for c in r)
                A(f'    ({cells},),')
            A('  ),')
            A(')')
            A('#par[]')
        elif k == "spacer":
            A('#par[]')
A('')

# ---------------- список источников ----------------
A('// ---------------- список использованных источников ----------------')
A('#center-section("СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ")')
for s in data["sources"]:
    A(f'#par(first-line-indent: 0mm)[{esc(s)}]')
A('')

# ---------------- приложения ----------------
for app in data["appendices"]:
    A(f'// ---------------- приложение {app["letter"]} ----------------')
    A(f'#appendix("{app["letter"]}", [{esc(app["title"])}])[')
    for p in app.get("text", []):
        A(f'  #par[{esc(p)}]')
    A(']')
    A('')
    if app.get("sheet"):
        # путь относительно корня проекта (root=".." при компиляции)
        rel = "/stp/out/" + os.path.basename(app["sheet"])
        A(f'#a3-sheet({tstr(rel)})')
        A('')

# ---------------- ведомость документов ----------------
A('// ---------------- ведомость документов ----------------')
A('#center-section("ВЕДОМОСТЬ ДОКУМЕНТОВ")')
rows = data["doc_list"]["rows"]
ncol = max(len(r) for r in rows)
w = data["doc_list"].get("widths") or [1] * ncol
cols = ", ".join(f"{x}fr" for x in w[:ncol])
A('#data-table(')
A(f'  ({cols}),')
A('  (')
for r in rows:
    cells = ", ".join(f'[{esc(c)}]' for c in r)
    A(f'    ({cells},),')
A('  ),')
A(')')

os.makedirs(OUT_DIR, exist_ok=True)
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("wrote", OUT)
