# -*- coding: utf-8 -*-
"""Пересборка «Пояснительной записки» по образцу отчет.pdf (референс оформления):
титул + лист задания + содержание + тело; TNR 14, 1.15, отступ 1.25 см, поля 3/1.5/2/2;
таблицы 12pt с подписью НАДД, рисунки с подписью ПОД, номер страницы снизу справа;
без приложений.
"""
import copy, os
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = '/home/user/Kursachpnyavu'
IMG = os.path.join(ROOT, 'google_drive', 'img_pz')
ZAD = os.path.join(ROOT, 'google_drive', 'Лист задания КП ПнаЯВУШило.docx')
SRC = os.path.join(ROOT, 'google_drive', 'Пояснительная записка.docx')
OUT = '/tmp/pz_v2.docx'

# ---------- источник текстов: текущая v1 ----------
v1 = Document(SRC)
v1p = [p.text for p in v1.paragraphs]

def V1(i):
    return v1p[i]

doc = Document(ZAD)          # база: лист задания пользователя (его стили/формат не трогаем)
body = doc.element.body

# =====================================================================
# примитивы форматирования (всё прямым форматом)
# =====================================================================
TNR = 'Times New Roman'

def _rpr(bold=False, size=14, caps=False):
    rPr = OxmlElement('w:rPr')
    rf = OxmlElement('w:rFonts')
    rf.set(qn('w:ascii'), TNR); rf.set(qn('w:hAnsi'), TNR); rf.set(qn('w:cs'), TNR)
    rPr.append(rf)
    if bold:
        rPr.append(OxmlElement('w:b'))
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), str(size * 2)); rPr.append(sz)
    szcs = OxmlElement('w:szCs'); szcs.set(qn('w:val'), str(size * 2)); rPr.append(szcs)
    return rPr

def _pPr(kind):
    """kind: body blank h1 h1c h2 h3 cap_t cap_f title_r title_l title_c title_tab toc"""
    pPr = OxmlElement('w:pPr')
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:before'), '0'); sp.set(qn('w:after'), '0')
    sp.set(qn('w:line'), '276'); sp.set(qn('w:lineRule'), 'auto')   # 1.15
    pPr.append(sp)
    if kind in ('body', 'cap_t', 'title_l', 'title_c', 'title_r', 'title_tab', 'toc'):
        ind = OxmlElement('w:ind')
        ind.set(qn('w:firstLine'), '709')                            # 1.25 см
        if kind in ('cap_t', 'title_c', 'title_r', 'title_tab', 'toc'):
            ind.set(qn('w:firstLine'), '0')
        pPr.append(ind)
    if kind in ('h1', 'h2', 'h3', 'title_l', 'title_c'):
        ind = OxmlElement('w:ind'); ind.set(qn('w:firstLine'), '709')
        if kind == 'h1' or kind == 'h2' or kind == 'h3':
            pass
        pPr.append(ind) if kind in ('h1', 'h2', 'h3') else None
    if kind in ('body',):
        jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'both'); pPr.append(jc)
    if kind in ('h1c', 'cap_f', 'title_c', 'toc'):
        jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center'); pPr.append(jc)
    if kind == 'title_r':
        jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'right'); pPr.append(jc)
    return pPr

def para(text='', kind='body', bold=False, size=None, outline=None, runs=None, pagebreak=False):
    """runs: list[(text, bold)] для смешанного форматирования."""
    p = OxmlElement('w:p')
    if kind.startswith('h') or kind == 'h1c':
        s = size or (16 if kind in ('h1', 'h1c') else 14)
        b = True
    else:
        s = size or 14
        b = bold
    pPr = _pPr(kind)
    if outline is not None:
        ol = OxmlElement('w:outlineLvl'); ol.set(qn('w:val'), str(outline)); pPr.append(ol)
    if pagebreak:
        r = OxmlElement('w:r'); br = OxmlElement('w:br'); br.set(qn('w:type'), 'page')
        r.append(br); p.append(pPr); p.append(r)
        body.insert(len(body) - 1, p)
        return p
    p.append(pPr)
    items = runs if runs is not None else [(text, b)]
    for txt, bb in items:
        if txt == '':
            continue
        r = OxmlElement('w:r')
        r.append(_rpr(bold=bb, size=s))
        t = OxmlElement('w:t'); t.set(qn('xml:space'), 'preserve')
        # \n -> w:br
        parts = txt.split('\n')
        for i, seg in enumerate(parts):
            if i > 0:
                br = OxmlElement('w:br'); r.append(br)
            if seg:
                tt = OxmlElement('w:t'); tt.set(qn('xml:space'), 'preserve'); tt.text = seg
                r.append(tt)
        p.append(r)
    body.insert(len(body) - 1, p)
    return p

def tabstop(p_el, pos_twips=9354):
    pPr = p_el.find(qn('w:pPr'))
    tabs = OxmlElement('w:tabs')
    tb = OxmlElement('w:tab')
    tb.set(qn('w:val'), 'right'); tb.set(qn('w:pos'), str(pos_twips))
    tabs.append(tb); pPr.append(tabs)

print('helpers ok')

# =====================================================================
# ТИТУЛЬНЫЙ ЛИСТ (перед содержимым задания)
# =====================================================================
def build_title():
    seq = [
        ('Министерство образования Республики Беларусь', 'title_c'),
        ('', 'blank'),
        ('Учреждение образования', 'title_c'),
        ('«Белорусский государственный университет', 'title_c'),
        ('информатики и радиоэлектроники»', 'title_c'),
        ('', 'blank'),
        ('Факультет компьютерных систем и сетей', 'title_l'),
        ('', 'blank'),
        ('Кафедра электронных вычислительных машин', 'title_l'),
        ('', 'blank'),
        ('Дисциплина: Программирование на языках высокого уровня', 'title_l'),
        ('', 'blank'),
        ('К ЗАЩИТЕ ДОПУСТИТЬ', 'title_r'),
        ('__________ А. М. Ковальчук', 'title_r'),
        ('', 'blank'), ('', 'blank'), ('', 'blank'), ('', 'blank'), ('', 'blank'),
        ('ПОЯСНИТЕЛЬНАЯ ЗАПИСКА', 'title_c'),
        ('к курсовому проекту', 'title_c'),
        ('на тему', 'title_c'),
        ('', 'blank'),
        ('УЧЕТ АВТОМОБИЛЕЙ В ТАКСОПАРКЕ', 'title_c'),
        ('', 'blank'), ('', 'blank'),
        ('БГУИР КП 6-05-0611-05 315 ПЗ', 'title_c'),
        ('', 'blank'), ('', 'blank'), ('', 'blank'), ('', 'blank'),
    ]
    for text, kind in seq:
        para(text, kind)
    p = para('Студент гр.550503', 'title_tab')
    r = OxmlElement('w:r'); r.append(_rpr(False, 14))
    r.append(OxmlElement('w:tab'))
    t = OxmlElement('w:t'); t.text = 'Шило Д. Р.'
    r.append(t); p.append(r)
    tabstop(p)
    para('', 'blank')
    p = para('Руководитель', 'title_tab')
    r = OxmlElement('w:r'); r.append(_rpr(False, 14))
    r.append(OxmlElement('w:tab'))
    t = OxmlElement('w:t'); t.text = 'Ковальчук А. М.'
    r.append(t); p.append(r)
    tabstop(p)
    para('', 'blank'), para('', 'blank'),
    para('МИНСК 2026', 'title_c')
    # вставить все созданные абзацы ПЕРЕД содержимым задания
    created = [el for el in body if el.tag == qn('w:p')]
    # все абзацы до первого элемента задания: задание начинается с первого ДО сих пор существовавшего
    return created

# разделяем: соберём титул в отдельный список и вставим перед первым элементом задания
first_zad = body[0]
new_nodes = []
def capture(fn):
    """выполнить fn, вернуть созданные элементы (вставляются перед sectPr)."""
    n_before = len(body)
    fn()
    n = len(body) - n_before
    return list(body)[n_before - 1 : n_before - 1 + n]

title_nodes = capture(build_title)
for node in title_nodes:
    body.remove(node)
for node in title_nodes:
    first_zad.addprevious(node)

# разрыв страницы между титулом и заданием
pb = OxmlElement('w:p')
r = OxmlElement('w:r'); br = OxmlElement('w:br'); br.set(qn('w:type'), 'page')
r.append(br); pb.append(r)
first_zad.addprevious(pb)

print('title ok, nodes:', len(title_nodes))

# =====================================================================
# СОДЕРЖАНИЕ + секция 2 (после задания)
# =====================================================================
from docx.enum.style import WD_STYLE_TYPE

# стили TOC 1/2 (нужны для поля содержания)
for nm, ind in (('TOC 1', '0'), ('TOC 2', '425')):
    try:
        st = doc.styles[nm]
    except KeyError:
        st = doc.styles.add_style(nm, WD_STYLE_TYPE.PARAGRAPH)
    st.font.name = TNR; st.font.size = Pt(14)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), TNR)
    pPr = st.element.get_or_add_pPr()
    sp = OxmlElement('w:spacing'); sp.set(qn('w:before'), '0'); sp.set(qn('w:after'), '0')
    sp.set(qn('w:line'), '276'); sp.set(qn('w:lineRule'), 'auto')
    pPr.append(sp)
    ind_el = OxmlElement('w:ind'); ind_el.set(qn('w:left'), ind); pPr.append(ind_el)
    tabs = OxmlElement('w:tabs')
    tb = OxmlElement('w:tab'); tb.set(qn('w:val'), 'right'); tb.set(qn('w:leader'), 'dot'); tb.set(qn('w:pos'), '9354')
    tabs.append(tb); pPr.append(tabs)

def toc_entry(text, page, lvl):
    p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    ps = OxmlElement('w:pStyle'); ps.set(qn('w:val'), 'TOC %d' % lvl); pPr.append(ps)
    ind = OxmlElement('w:ind'); ind.set(qn('w:left'), '0' if lvl == 1 else '425'); pPr.append(ind)
    tabs = OxmlElement('w:tabs')
    tb = OxmlElement('w:tab'); tb.set(qn('w:val'), 'right'); tb.set(qn('w:leader'), 'dot'); tb.set(qn('w:pos'), '9354')
    tabs.append(tb); pPr.append(tabs)
    p.append(pPr)
    r = OxmlElement('w:r'); r.append(_rpr(False, 14))
    t = OxmlElement('w:t'); t.set(qn('xml:space'), 'preserve'); t.text = text
    r.append(t)
    r.append(OxmlElement('w:tab'))
    t2 = OxmlElement('w:t'); t2.text = str(page)
    r.append(t2)
    p.append(r)
    body.insert(len(body) - 1, p)
    return p

para('СОДЕРЖАНИЕ', 'h1c')
para('', 'blank')

# поле TOC: begin/instr/separate ... end (содержимое — заглушки, Word обновит по F9/печать)
toc_entries = [
    ('Введение', 6, 1), ('1 Обзор литературы', 8, 1), ('1.1 Обзор аналогов', 8, 2),
    ('1.2 Обзор информационных технологий', 9, 2), ('1.3 Постановка задачи', 10, 2),
    ('2 Функциональное проектирование', 13, 1), ('2.1 Структура входных и выходных данных', 13, 2),
    ('2.2 Разработка диаграммы классов', 15, 2), ('2.3 Описание классов', 15, 2),
    ('3 Разработка программных модулей', 18, 1), ('3.1 Разработка схем алгоритмов', 18, 2),
    ('3.2 Разработка алгоритмов', 20, 2), ('4 Результаты работы программы', 22, 1),
    ('Заключение', 28, 1), ('Список использованных источников', 29, 1),
]
first_toc = toc_entry(*toc_entries[0])
# вставить поле
pPr0 = first_toc.find(qn('w:pPr'))
def _field_run(kind, instr=None):
    r = OxmlElement('w:r'); r.append(_rpr(False, 14))
    if kind == 'begin':
        fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), 'begin'); r.append(fc)
    elif kind == 'instr':
        it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = instr
        r.append(it)
    elif kind == 'separate':
        fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), 'separate'); r.append(fc)
    elif kind == 'end':
        fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), 'end'); r.append(fc)
    return r
first_toc.insert(1, _field_run('begin'))
first_toc.insert(2, _field_run('instr', ' TOC \\o "1-2" \\h \\z \\u '))
first_toc.insert(3, _field_run('separate'))
for e in toc_entries[1:]:
    toc_entry(*e)
last_toc = list(body)[-2]   # последний вставленный toc-абзац (перед sectPr)
last_toc.append(_field_run('end'))

# разрыв страницы перед ВВЕДЕНИЕМ (содержание на отдельной странице) — см. ниже в теле
print('toc ok')

# =====================================================================
# РАЗДЕЛЫ: sectPr + футер
# =====================================================================
body_sectPr = body.find(qn('w:sectPr'))
sect1 = copy.deepcopy(body_sectPr)
# очистить ссылки на колонтитулы в секции 1
for tag in ('w:headerReference', 'w:footerReference', 'w:titlePg'):
    for el in sect1.findall(qn(tag)):
        sect1.remove(el)
tp = OxmlElement('w:titlePg')  # не нужен в секции 1 — убран; тип разрыва
typ = OxmlElement('w:type'); typ.set(qn('w:val'), 'nextPage')
sect1.insert(0, typ)
brk = OxmlElement('w:p')
pPr = OxmlElement('w:pPr'); pPr.append(sect1); brk.append(pPr)
# вставить разрыв после последнего элемента задания = перед первым узлом титула? нет:
# секция 1 = титул+задание; разрыв идёт ПОСЛЕ задания, т.е. перед СОДЕРЖАНИЕМ
# найдём абзац 'СОДЕРЖАНИЕ'
body.insert(list(body).index(body_sectPr), brk)   # перед body sectPr? нет — нужно перед СОДЕРЖАНИЕМ
# переместим: сейчас brk стоит перед sectPr (конец). Найдём абзац СОДЕРЖАНИЕ и перенесём
for el in body:
    if el.tag == qn('w:p') and ''.join(t.text or '' for t in el.iter(qn('w:t'))) == 'СОДЕРЖАНИЕ':
        body.remove(brk)
        el.addprevious(brk)
        break

# поля страниц секций: 3 / 1.5 / 2 / 2 см
for sp in (sect1, body_sectPr):
    for tag in ('w:pgMar',):
        m = sp.find(qn(tag))
        if m is None:
            m = OxmlElement('w:pgMar'); sp.append(m)
        m.set(qn('w:top'), '1701'); m.set(qn('w:right'), '850')
        m.set(qn('w:bottom'), '1134'); m.set(qn('w:left'), '1134')
        m.set(qn('w:header'), '850'); m.set(qn('w:footer'), '567')
for sp in (sect1, body_sectPr):           # сквозная нумерация страниц (как в эталоне)
    pg = sp.find(qn('w:pgNumType'))
    if pg is not None:
        sp.remove(pg)
# titlePg в секции 2 (содержание без номера)
tpg = body_sectPr.find(qn('w:titlePg'))
if tpg is None:
    body_sectPr.append(OxmlElement('w:titlePg'))
print('sections ok')

# =====================================================================
# ТЕЛО
# =====================================================================
import re
from docx.shared import Cm as _Cm
from docx.text.paragraph import Paragraph as _P

FIGMAP = {'1': '2.1', '2': '3.1', '3': '3.2', '4': '4.1', '5': '4.2', '6': '4.3', '7': '4.4', '8': '4.5'}
def fix_refs(t):
    t = re.sub(r'(рисунк\w*\s+)(\d)\b', lambda m: m.group(1) + FIGMAP[m.group(2)], t)
    t = re.sub(r'(таблиц\w*\s+)(\d)\b', lambda m: m.group(1) + '2.' + m.group(2), t)
    return t

def add_image(fname, width_cm, cap_no, cap_text):
    para('', 'blank')
    p = para('', 'cap_f')
    _P(p, doc).add_run().add_picture(os.path.join(IMG, fname), width=_Cm(width_cm))
    para('Рисунок %s – %s' % (cap_no, cap_text), 'cap_f')
    para('', 'blank')

def add_table(cap_no, cap_text, headers, rows, widths):
    para('', 'blank')
    para('Таблица %s – %s' % (cap_no, cap_text), 'cap_t')
    tbl = OxmlElement('w:tbl')
    tblPr = OxmlElement('w:tblPr')
    for tag, attrs in (('w:tblStyle', {'w:val': 'TableGrid'}),):
        e = OxmlElement(tag)
        for k, v in attrs.items():
            e.set(qn(k), v)
        tblPr.append(e)
    tw = OxmlElement('w:tblW'); tw.set(qn('w:w'), '9354'); tw.set(qn('w:type'), 'dxa'); tblPr.append(tw)
    borders = OxmlElement('w:tblBorders')
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        b = OxmlElement('w:' + side)
        b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), '4'); b.set(qn('w:color'), '000000')
        borders.append(b)
    tblPr.append(borders)
    jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center'); tblPr.append(jc)
    cellmar = OxmlElement('w:tblCellMar')
    for side, w in (('left', '108'), ('right', '108')):
        m = OxmlElement('w:' + side); m.set(qn('w:w'), w); m.set(qn('w:type'), 'dxa'); cellmar.append(m)
    tblPr.append(cellmar)
    tbl.append(tblPr)
    grid = OxmlElement('w:tblGrid')
    for wcm in widths:
        gc = OxmlElement('w:gridCol'); gc.set(qn('w:w'), str(int(wcm * 567))); grid.append(gc)
    tbl.append(grid)
    def cell(text, bold, width_cm):
        tc = OxmlElement('w:tc')
        tcPr = OxmlElement('w:tcPr')
        tcw = OxmlElement('w:tcW'); tcw.set(qn('w:w'), str(int(width_cm * 567))); tcw.set(qn('w:type'), 'dxa')
        tcPr.append(tcw); tc.append(tcPr)
        p = OxmlElement('w:p')
        pPr = OxmlElement('w:pPr')
        sp = OxmlElement('w:spacing'); sp.set(qn('w:before'), '0'); sp.set(qn('w:after'), '0')
        sp.set(qn('w:line'), '276'); sp.set(qn('w:lineRule'), 'auto')
        pPr.append(sp); p.append(pPr)
        r = OxmlElement('w:r'); r.append(_rpr(bold, 12))
        t = OxmlElement('w:t'); t.set(qn('xml:space'), 'preserve'); t.text = text
        r.append(t); p.append(r)
        tc.append(p)
        return tc
    for ri, row in enumerate([headers] + rows):
        tr = OxmlElement('w:tr')
        if ri == 0:
            trPr = OxmlElement('w:trPr'); th = OxmlElement('w:tblHeader'); trPr.append(th); tr.append(trPr)
        for ci, val in enumerate(row):
            tr.append(cell(val, ri == 0, widths[ci]))
        tbl.append(tr)
    body.insert(len(body) - 1, tbl)
    para('', 'blank')

# ---------------- ВВЕДЕНИЕ ----------------
def page_break():
    pp = OxmlElement('w:p'); r = OxmlElement('w:r'); br = OxmlElement('w:br')
    br.set(qn('w:type'), 'page'); r.append(br); pp.append(r)
    body.insert(len(body) - 1, pp)

page_break()   # содержание занимает свою страницу
para('ВВЕДЕНИЕ', 'h1c', outline=0)
para('', 'blank')
for i in (4, 5, 6, 7, 8, 9, 10):
    para(fix_refs(V1(i).strip()), 'body')

# ---------------- 1 ОБЗОР ЛИТЕРАТУРЫ ----------------
pp = OxmlElement('w:p'); r = OxmlElement('w:r'); br = OxmlElement('w:br'); br.set(qn('w:type'), 'page')
r.append(br); pp.append(r); body.insert(len(body) - 1, pp)
para('1 Обзор литературы', 'h1', outline=0)
para('', 'blank')
para('1.1 Обзор аналогов', 'h2', outline=1)
para('', 'blank')
for i in range(16, 46):
    t = V1(i)
    if t.strip() == '':
        continue
    para(fix_refs(t.strip()), 'body')
para('', 'blank')
para('1.2 Обзор информационных технологий', 'h2', outline=1)
para('', 'blank')
for i in range(49, 56):
    t = V1(i)
    if t.strip() == '':
        continue
    para(fix_refs(t.strip()), 'body')
para('', 'blank')
para('1.3 Постановка задачи', 'h2', outline=1)
para('', 'blank')
for i in range(59, 76):
    t = V1(i)
    if t.strip() == '':
        continue
    para(fix_refs(t.strip()), 'body')

# ---------------- 2 ФУНКЦИОНАЛЬНОЕ ПРОЕКТИРОВАНИЕ ----------------
pp = OxmlElement('w:p'); r = OxmlElement('w:r'); br = OxmlElement('w:br'); br.set(qn('w:type'), 'page')
r.append(br); pp.append(r); body.insert(len(body) - 1, pp)
para('2 Функциональное проектирование', 'h1', outline=0)
para('', 'blank')
para('2.1 Структура входных и выходных данных', 'h2', outline=1)
para('', 'blank')
para(fix_refs(V1(78).strip()), 'body')
para(fix_refs(V1(79).strip()), 'body')
add_table('2.1', 'Файлы данных программы',
    ['Файл', 'Тип и формат', 'Назначение'],
    [['taxi.dat', 'Двоичный файл с записями фиксированной длины и заголовком TAXIPARK',
      'Сведения об автомобилях таксопарка: государственный номер, VIN, марка, модель, цвет, год выпуска, пробег, тип топлива и расход, дата окончания страховки, статус, тариф и данные водителя.'],
     ['taxi.idx', 'Двоичный файл с заголовком TAXIIDX1',
      'Первичный индекс: государственный номер и смещение записи в файле taxi.dat.'],
     ['trips.dat', 'Двоичный файл с записями фиксированной длины и заголовком TAXITRIP',
      'Журнал поездок: дата, государственный номер автомобиля, водитель и расстояние в километрах.'],
     ['taxi.txt', 'Текстовый файл с разделителем |', 'Читаемое представление записей об автомобилях.'],
     ['trips.txt', 'Текстовый файл с разделителем |', 'Читаемое представление журнала поездок.']],
    [2.2, 7.2, 8.1])
para(fix_refs(V1(83).strip()), 'body')
add_table('2.2', 'Поля записи об автомобиле (основные)',
    ['Поле', 'Описание'],
    [['driverName', 'ФИО закреплённого водителя'],
     ['driverLicense', 'Номер водительского удостоверения'],
     ['driverExperience', 'Стаж вождения в годах']],
    [5.0, 12.5])
para(fix_refs(V1(87).strip()), 'body')
add_table('2.3', 'Поля записи об автомобиле (дополнительные)',
    ['Статус', 'Код', 'Описание'],
    [['В парке', '1', 'Автомобиль не задействован в перевозках и доступен для назначения.'],
     ['На линии', '2', 'Автомобиль выполняет поездки.'],
     ['В ремонте', '3', 'Автомобиль проходит техническое обслуживание.']],
    [3.2, 1.8, 12.5])
para(fix_refs(V1(91).strip()), 'body')
add_table('2.4', 'Поля записи о поездке',
    ['Поле', 'Описание'],
    [['date', 'Дата поездки (год, месяц, день)'],
     ['stateNumber', 'Государственный номер автомобиля'],
     ['driverName', 'Водитель автомобиля'],
     ['distance', 'Расстояние поездки в километрах']],
    [5.0, 12.5])
para(fix_refs(V1(95).strip()), 'body')
para(fix_refs(V1(96).strip()), 'body')
add_table('2.5', 'Выходные данные программы',
    ['Файл', 'Тип и формат', 'Содержание'],
    [['taxi.dat', 'Двоичный файл с записями фиксированной длины', 'Сведения об автомобилях таксопарка.'],
     ['taxi.idx', 'Двоичный файл индексов', 'Связка государственного номера и смещения записи в файле taxi.dat.'],
     ['trips.dat', 'Двоичный файл с записями фиксированной длины', 'Записи журнала поездок.'],
     ['taxi.txt', 'Текстовый файл с разделителем |', 'Сведения об автомобилях таксопарка.'],
     ['trips.txt', 'Текстовый файл с разделителем |', 'Записи журнала поездок.']],
    [2.2, 7.2, 8.1])
para(fix_refs(V1(100).strip()), 'body')

para('', 'blank')
para('2.2 Разработка диаграммы классов', 'h2', outline=1)
para('', 'blank')
para(fix_refs(V1(104).strip()), 'body')
add_image('diag_classes.png', 13.0, '2.1', 'Схема классов программного комплекса')
print('body 1-2 ok')

# ---------------- 2.3 ОПИСАНИЕ КЛАССОВ ----------------
para('', 'blank')
para('2.3 Описание классов', 'h2', outline=1)
para('', 'blank')
para('Программный комплекс разбивается на логически независимые модули: иерархию транспортных средств, шаблонные контейнеры и алгоритмы, управляющий класс таксопарка, классы файлового хранилища и иерархию исключений.', 'body')
para('', 'blank')
para('2.3.1 Иерархия транспортных средств', 'h3', outline=2)
items = [
 '1. Vehicle (транспортное средство) – базовый абстрактный класс, хранит общие атрибуты: марку brand, цвет color, год выпуска year и пробег mileage. Объявляет виртуальные методы ввода input() и вывода print_full(), определения типа автомобиля type_name(), стоимости пробега cost_per_km() и признака экологической скидки has_eco_discount().',
 '2. Car (легковой автомобиль) – класс-наследник Vehicle, добавляет модель model, тип топлива fuelType (бензин, дизель, газ, электричество, гибрид) и средний расход топлива fuelConsumption. Метод fuel_name() возвращает название топлива.',
 '3. TaxiCar (автомобиль такси) – класс-наследник Car, вводит признаки такси: государственный номер stateNumber (уникальный ключ записи), VIN-код vin, дату окончания страховки insuranceEnd, статус status (в парке, на линии, в ремонте), тариф tariff (BYN за километр) и данные закреплённого водителя – ФИО driverName, номер удостоверения driverLicense и стаж driverExperience. Методы input() и print_full() переопределены для полного ввода-вывода записи.',
 '4. SedanTaxi (седан) – класс-наследник TaxiCar, дополнительное поле – объём багажника trunkVolume в литрах.',
 '5. MinivanTaxi (минивэн) – класс-наследник TaxiCar, дополнительное поле – число пассажирских мест seats.',
 '6. ElectricTaxi (электромобиль) – класс-наследник TaxiCar, дополнительное поле – ёмкость батареи batteryCapacity в кВт·ч. Тип топлива всегда электричество, предусмотрен расчёт стоимости пробега с экологической скидкой.',
]
for t in items:
    para(t, 'body')
para('', 'blank')
para('2.3.2 Контейнеры и алгоритмы', 'h3', outline=2)
for t in [
 '1. CarItem (элемент контейнера) объединяет ключ – государственный номер – и указатель на объект TaxiCar (объект принадлежит элементу и удаляется в деструкторе, копии глубокие через clone()); операции сравнения обеспечивают упорядочивание элементов в дереве поиска.',
 '2. Container (контейнер) – собственный шаблонный контейнер в виде бинарного дерева поиска: узел Node (значение и указатели left, right, parent), итератор BSTIterator и набор алгоритмов (фильтрация, подсчёт). Методы insert_node(), remove_node(), find(), обход элементов и проверка упорядоченности дерева. Программа не использует контейнеры стандартной библиотеки.',
]:
    para(t, 'body')
para('', 'blank')
para('2.3.3 Управляющий класс', 'h3', outline=2)
for t in [
 '1. TaxiPark (таксопарк) объединяет контейнер автомобилей tree, вторичные индексы и журналы: ассоциативный массив vinIndex (VIN – государственный номер), журнал отмены действий undoLog (добавление, редактирование, удаление) и журнал поездок tripLog.',
 '2. Методы класса: add(), remove(), edit() и undo_last() – операции с записями и отмена последних действий; find(), find_by_vin(), find_by_status(), find_by_brand() – поиск; sorted() – шесть вариантов сортировки (государственный номер, марка, модель, год, пробег, страховка); filter(), statistics(), insurance_expiring(), status_counts() и apply_eco_discount() – отчёты и алгоритмы; add_trip() и trip_list() – журнал поездок.',
]:
    para(t, 'body')
para('', 'blank')
para('2.3.4 Файловое хранилище и обработка исключений', 'h3', outline=2)
for t in [
 '1. FileStore (файловое хранилище) обеспечивает сохранение и загрузку данных: методы save_binary() и load_binary() работают с файлами taxi.dat и taxi.idx (прямой доступ по государственному номеру), save_trips_binary() и load_trips_binary() – с журналом trips.dat, save_text() и load_text() – с текстовым представлением taxi.txt, save_trips_text() и load_trips_text() – с trips.txt.',
 '2. Проверка ввода выполняется классом SafeFunc (целые и вещественные числа с контролем диапазона, даты, строки), обработка ошибок – иерархией исключений MyException: Exc_input (ошибки ввода), Exc_container (ошибки контейнера), Exc_file (ошибки файлов), Exc_undo (ошибки отмены действий).',
]:
    para(t, 'body')
para('Наследование является основным механизмом, использованным при проектировании системы: классы-наследники повторяют признаки и поведение базовых классов и дополняют их новыми полями и методами.', 'body')

# ---------------- 3 РАЗРАБОТКА ПРОГРАММНЫХ МОДУЛЕЙ ----------------
page_break()
para('3 Разработка программных модулей', 'h1', outline=0)
para('', 'blank')
para('В программном комплексе выделяются модули хранения данных, обработки операций таксопарка, файлового хранилища и шаблонных алгоритмов. Для проектирования выбраны два ключевых метода: вставка записи об автомобиле в бинарное дерево поиска и загрузка автомобилей из текстового файла.', 'body')
para('', 'blank')
para('3.1 Разработка схем алгоритмов', 'h2', outline=1)
para('', 'blank')
para('Первый алгоритм реализует вставку нового элемента в бинарное дерево поиска с сохранением его свойств в методе insert_node. Значение вставляется в пустое поддерево либо рекурсивно сопоставляется с данными текущего узла и направляется в левое или правое поддерево; дубликаты ключей не вставляются. Схема алгоритма приведена на рисунке 3.1.', 'body')
add_image('scheme_insert.png', 13.5, '3.1', 'Схема алгоритма метода insert_node')
para('Второй алгоритм выполняет загрузку автомобилей из текстового файла в методе load_text. Файл читается построчно, пустые строки и заголовок пропускаются, из строк данных создаются объекты SedanTaxi, MinivanTaxi и ElectricTaxi, которые добавляются в дерево таксопарка. Схема алгоритма приведена на рисунке 3.2.', 'body')
add_image('scheme_load.png', 13.5, '3.2', 'Схема алгоритма метода load_text')

para('', 'blank')
para('3.2 Разработка алгоритмов', 'h2', outline=1)
para('', 'blank')
para('3.2.1 Алгоритм вставки элемента в бинарное дерево поиска', 'h3', outline=2)
para('Метод Container::insert_node(Node* node, Node* parent, const T& value, bool& added).', 'body', runs=[('Метод Container::insert_node(Node* node, Node* parent, const T& value, bool& added).', True)])
para('Входные данные:', 'body', runs=[('Входные данные:', True), (' текущий узел дерева node, родительский узел parent, вставляемое значение value (запись об автомобиле), флаг added.', False)])
para('Выходные данные:', 'body', runs=[('Выходные данные:', True), (' указатель на корень поддерева, обновлённая структура дерева.', False)])
for t in [
 'Шаг 1. Проверяется, существует ли текущий узел дерева (node == nullptr).',
 'Шаг 2. Если узел пуст, создаётся новый узел Node с переданным значением value и родителем parent; флаг added устанавливается в значение true, и новый узел возвращается как корень текущего поддерева. Алгоритм завершается.',
 'Шаг 3. Если узел существует, переданное значение сравнивается с данными текущего узла (value < node->data).',
 'Шаг 4. Если значение меньше данных узла, метод рекурсивно вызывается для левого поддерева (node->left); результат присваивается указателю node->left.',
 'Шаг 5. Если значение больше данных узла, метод рекурсивно вызывается для правого поддерева (node->right); результат присваивается указателю node->right.',
 'Шаг 6. Если значение равно данным узла (государственные номера уникальны), дубликат не вставляется, флаг added остаётся равным false.',
 'Шаг 7. Метод возвращает указатель на текущий узел, который присваивается связи в родительском узле. Алгоритм завершает работу.',
]:
    i = t.index('. ')
    para(t, 'body', runs=[(t[:i + 1], True), (t[i + 1:], False)])
para('', 'blank')
para('3.2.2 Алгоритм загрузки автомобилей из текстового файла', 'h3', outline=2)
para('', 'body', runs=[('Метод FileStore::load_text(TaxiPark& park, const std::string& path).', True)])
para('', 'body', runs=[('Входные данные:', True), (' текстовый файл taxi.txt с записями об автомобилях, поля разделены символом |.', False)])
para('', 'body', runs=[('Выходные данные:', True), (' автомобили, добавленные в дерево таксопарка.', False)])
for t in [
 'Шаг 1. Создаётся объект std::ifstream для чтения файла taxi.txt. Если файл не открыт, выводится сообщение об ошибке (исключение Exc_file), и алгоритм завершается.',
 'Шаг 2. Запускается цикл построчного чтения файла с помощью std::getline до конца файла (EOF).',
 'Шаг 3. Пустые строки и строка заголовка (не начинающаяся с кода типа автомобиля) пропускаются, выполняется переход к следующей итерации.',
 'Шаг 4. Для строки данных вызывается метод TaxiCar::from_text: из строки поочерёдно извлекаются код типа, государственный номер, VIN, марка, модель, цвет, год выпуска, пробег, тип топлива и расход, дата окончания страховки, статус, тариф, данные водителя и дополнительное поле; числовые значения преобразуются в типы int и double.',
 'Шаг 5. По коду типа создаётся объект SedanTaxi, MinivanTaxi или ElectricTaxi; прочитанная запись сохраняется во временном списке. При ошибке формата выводится сообщение с указанием номера строки.',
 'Шаг 6. Таксопарк очищается, и прочитанные записи добавляются в дерево методом add; дубликаты ключей пропускаются с предупреждением.',
 'Шаг 7. Выводится сообщение об успешной загрузке с числом загруженных записей. Алгоритм завершает работу.',
]:
    i = t.index('. ')
    para(t, 'body', runs=[(t[:i + 1], True), (t[i + 1:], False)])

# ---------------- 4 РЕЗУЛЬТАТЫ ----------------
page_break()
para('4 Результаты работы программы', 'h1', outline=0)
para('', 'blank')
para('Разработанная программа «Учёт автомобилей в таксопарке» объединяет консольный интерфейс, управляющий класс TaxiPark с контейнером-деревом поиска и алгоритмами, подсистему файлового хранилища FileStore и модуль проверки ввода. Проверка работоспособности выполнена на контрольных примерах: в таксопарк добавлены седан Toyota Camry (государственный номер 1234-AB-7), минивэн Kia Carnival (5678-CD-1) и электромобиль Hyundai Ioniq5 (9012-EF-3).', 'body')
para('При запуске программа выводит главное меню и автоматически загружает данные из файлов taxi.dat, taxi.idx и trips.dat. При добавлении автомобиля программа запрашивает марку, цвет, год выпуска, пробег, модель, тип топлива и расход, государственный номер, VIN-код, дату окончания страховки, статус, тариф и данные закреплённого водителя, после чего запись добавляется в дерево поиска. Вид добавления автомобиля показан на рисунке 4.1.', 'body')
add_image('shot1_add.png', 15.5, '4.1', 'Добавление автомобиля в таксопарк')
para('Вывод автомобилей выполняется с сортировкой по шести полям: государственному номеру, марке, модели, году выпуска, пробегу и дате окончания страховки. На рисунке 4.2 приведён вывод всех автомобилей, отсортированных по государственному номеру и по пробегу.', 'body')
add_image('shot2_sorted.png', 15.5, '4.2', 'Вывод автомобилей, отсортированных по различным полям')
para('Поиск автомобиля выполняется по государственному номеру, VIN-коду, статусу и марке. В отчётах рассчитываются общий, средний, минимальный и максимальный пробег, средний расход топлива и средняя стоимость километра пробега. Результаты поиска и статистика показаны на рисунке 4.3.', 'body')
add_image('shot3_find_stats.png', 15.5, '4.3', 'Поиск автомобиля и статистика таксопарка')
para('Журнал поездок хранит дату, государственный номер автомобиля, водителя и расстояние. На рисунке 4.4 представлено добавление и просмотр журнала поездок с указанием общего числа поездок и суммарного километража.', 'body')
add_image('shot4_trips.png', 15.5, '4.4', 'Ведение журнала поездок')
para('При завершении работы данные сохраняются в двоичные файлы taxi.dat, taxi.idx и trips.dat либо в текстовые файлы taxi.txt и trips.txt. При следующем запуске данные автоматически загружаются из файлов. Сохранение данных и завершение работы программы показано на рисунке 4.5.', 'body')
add_image('shot5_save.png', 15.5, '4.5', 'Сохранение данных и завершение работы программы')
para('Таким образом, в ходе тестирования подтверждён заявленный функционал программы: учёт автомобилей, поиск, сортировка, редактирование, формирование отчётов, ведение журнала поездок и хранение данных в файлах.', 'body')

# ---------------- ЗАКЛЮЧЕНИЕ ----------------
page_break()
para('ЗАКЛЮЧЕНИЕ', 'h1c', outline=0)
para('', 'blank')
for t in [
 'В ходе выполнения курсового проекта разработана программа «Учёт автомобилей в таксопарке» на языке программирования C++. Программа предназначена для учёта автомобилей таксопарка, поиска и сортировки записей, формирования отчётов, ведения журнала поездок и хранения данных в файлах. Основная цель проекта достигнута: реализовано автономное локальное приложение без привлечения сторонних систем управления базами данных.',
 'Разработка, компиляция и тестирование программы выполнены на персональном компьютере под управлением операционной системы Microsoft Windows в интегрированной среде разработки Microsoft Visual Studio. Взаимодействие оператора с программой осуществляется через клавиатуру и монитор в режиме консольного диалогового окна.',
 'Разработанная программа обеспечивает полный цикл работы с учётными данными: добавление, редактирование и удаление автомобилей, поиск по различным ключам, шесть вариантов сортировки, формирование статистики и отчётов, ведение журнала поездок, отмену последних действий, сохранение и загрузку данных в двоичных и текстовых файлах. Для повышения надёжности предусмотрены проверка ввода и обработка исключительных ситуаций при некорректном вводе, работе с файлами и контейнером.',
 'Перспективы дальнейшего развития программы связаны с разработкой графического пользовательского интерфейса, расширением аналитической отчётности по периодам и автомобилям, а также хранением данных в системе управления базами данных.',
]:
    para(t, 'body')

# ---------------- СПИСОК ИСТОЧНИКОВ ----------------
page_break()
para('СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ', 'h1c', outline=0)
para('', 'blank')
for t in [
 '[1] ГОСТ 19.701-2023. Система стандартов по информации, библиотечному и издательскому делу. Библиографическая запись. Сокращение слов на русском языке. Общие требования и правила. – Минск : Госстандарт, 2023.',
 '[2] Луцик, Ю. А. Объектно-ориентированное программирование на языке C++ : учебное пособие / Ю. А. Луцик, В. Н. Комличенко. – Минск : БГУИР, 2008. – 266 с.',
 '[3] Страуструп, Б. Язык программирования С++. Краткий курс / Б. Страуструп ; пер. с англ. – 2-е изд. – Москва : Вильямс, 2019. – 320 с.',
 '[4] Буч, Г. Объектно-ориентированный анализ и проектирование с примерами приложений на C++ / Г. Буч. – 3-е изд. – Москва : Вильямс, 2020. – 496 с.',
 '[5] Шилдт, Г. C++: базовый курс / Г. Шилдт. – 3-е изд. – Москва ; Санкт-Петербург : Диалектика, 2019. – 620 с.',
 '[6] 1С:Управление автотранспортом [Электронный ресурс] / Фирма «1С». – Режим доступа: https://1c.ru. – Дата доступа: 13.12.2026.',
 '[7] Drivvo – управление личным и рабочим транспортом [Электронный ресурс] / Drivvo. – Режим доступа: https://www.drivvo.com. – Дата доступа: 13.12.2026.',
 '[8] Документация по стандартной библиотеке C++ [Электронный ресурс] / cppreference.com. – Режим доступа: https://en.cppreference.com. – Дата доступа: 13.12.2026.',
 '[9] Документация Microsoft Visual Studio [Электронный ресурс] / Microsoft Learn. – Режим доступа: https://learn.microsoft.com/ru-ru/visualstudio. – Дата доступа: 13.12.2026.',
]:
    para(t, 'body')

# =====================================================================
# ФУТЕР С НОМЕРОМ СТРАНИЦЫ (секция 2: содержание + тело)
# =====================================================================
sec2 = doc.sections[1]
sec2.different_first_page_header_footer = True
ftr = sec2.footer
ftr.is_linked_to_previous = False
fp = ftr.paragraphs[0] if ftr.paragraphs else ftr.add_paragraph()
_jc = OxmlElement('w:jc'); _jc.set(qn('w:val'), 'right')
fp._p.get_or_add_pPr().append(_jc)
r1 = fp.add_run(); r1._r.append(_rpr(False, 14))
fc1 = OxmlElement('w:fldChar'); fc1.set(qn('w:fldCharType'), 'begin'); r1._r.append(fc1)
r2 = fp.add_run(); r2._r.append(_rpr(False, 14))
it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' PAGE '; r2._r.append(it)
r3 = fp.add_run(); r3._r.append(_rpr(False, 14))
fc2 = OxmlElement('w:fldChar'); fc2.set(qn('w:fldCharType'), 'separate'); r3._r.append(fc2)
r4 = fp.add_run('5'); r4._r.insert(0, _rpr(False, 14))
r5 = fp.add_run(); r5._r.append(_rpr(False, 14))
fc3 = OxmlElement('w:fldChar'); fc3.set(qn('w:fldCharType'), 'end'); r5._r.append(fc3)

# Word обновит поле содержания при открытии
from docx.oxml.ns import qn as _qn
_settings = doc.settings.element
_uf = _settings.find(_qn('w:updateFields'))
if _uf is None:
    _uf = OxmlElement('w:updateFields'); _settings.append(_uf)
_uf.set(_qn('w:val'), 'true')

doc.save(OUT)
print('saved', OUT, os.path.getsize(OUT))
