#!/bin/sh
# Полная пересборка комплекта документов курсового проекта по СТП 01-2024.
#   1) листы А3: диаграмма классов (приложение А) и схемы алгоритмов (Б, В);
#   2) пояснительная записка: .pdf (Typst) и .docx (python-docx).
set -e
cd "$(dirname "$0")"

python3 render.py sheet_diagram.typ out/sheet_a.pdf
python3 -c "import pymupdf; pymupdf.open('out/sheet_a.pdf')[0].get_pixmap(dpi=300).save('out/sheet_a.png')"
python3 make_scheme_sheets.py

python3 code/make_content.py
python3 code/build_pz_pdf.py
python3 -c "import typst; typst.compile('out/pz.typ', output='out/pz.pdf', format='pdf', root='..', font_paths=['fonts'])"
python3 code/build_pz.py
echo "OK: out/pz.pdf, out/3_Пояснительная_записка.docx"
