#!/usr/bin/env python3
"""Собирает листы А3 для приложений Б и В: блок-схема из исходного проекта
(схема вырезана из PDF) в моей рамке и основной надписи."""
import pymupdf, typst, os

HERE = os.path.dirname(os.path.abspath(__file__))
MM = 72 / 25.4
CLIP = pymupdf.Rect(21 * MM, 6 * MM, 414 * MM, 236 * MM)

SRC = {
    "b": "../work/takspark/5_Приложение_Б_Схема_алгоритма_оформления_поездки_ГУИР.550503.002_СА_с.29-29.pdf",
    "v": "../work/takspark/5_Приложение_В_Схема_алгоритма_сохранения_в_связанные_файлы_ГУИР.550503.003_СА_с.31-31.pdf",
}
META = {
    "b": ("ГУИР.550503.002 СА", "Оформление поездки", "Схема алгоритма"),
    "v": ("ГУИР.550503.003 СА", "Сохранение данных", "Схема алгоритма"),
}

for key, src in SRC.items():
    src = os.path.join(HERE, src)
    png = os.path.join(HERE, "out", f"draw_{key}.png")
    # перерисовываем обрезанную схему в 300 ppi
    d = pymupdf.open(src)
    d[0].get_pixmap(dpi=300, clip=CLIP).save(png)
    desig, t1, t2 = META[key]
    abs_png = f"/stp/out/draw_{key}.png"
    typ = os.path.join(HERE, "out", f"sheet_{key}.typ")
    open(typ, "w", encoding="utf-8").write(f"""#import "/stp/gost_sheet.typ": sheet
#sheet(
  block(width: 393mm, height: 230mm, clip: true, image("{abs_png}", width: 393mm, height: 230mm)),
  w: 420, h: 297,
  designation: "{desig}",
  title1: "{t1}",
  title2: "{t2}",
  liter: "Т",
  sheets: "1",
  doc-dev: "Шило",
  doc-check: "Ковальчук",
  doc-org: "ЭВМ, гр. 550503",
  top-label: "{desig}",
  body-x: 21, body-y: 6,
)
""")
    out = os.path.join(HERE, "out", f"sheet_{key}.pdf")
    typst.compile(typ, output=out, format="pdf", root=os.path.join(HERE, ".."), font_paths=[os.path.join(HERE, "fonts")])
    # растровая копия того же листа — для сборки .docx
    pymupdf.open(out)[0].get_pixmap(dpi=300).save(os.path.join(HERE, "out", f"sheet_{key}.png"))
    print("saved", out, "+ png")
