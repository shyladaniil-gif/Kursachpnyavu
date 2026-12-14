# -*- coding: utf-8 -*-
"""reportlab/docx рендер как в образце СДАЧА: TNR 14, поля 30/15/20/20,
номер внизу справа; заголовки разделов — bold с отступом 1.25 см,
ненумерованные — по центру; содержание — с точками-выносками."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak,
                                Table, TableStyle, Image, KeepTogether, Flowable)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

import os as _os
_FDIR = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "fonts")
pdfmetrics.registerFont(TTFont("MONO", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"))
pdfmetrics.registerFont(TTFont("MONO-B", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"))
pdfmetrics.registerFont(TTFont("TNR", _os.path.join(_FDIR, "times.ttf")))
pdfmetrics.registerFont(TTFont("TNR-B", _os.path.join(_FDIR, "timesbd.ttf")))
pdfmetrics.registerFont(TTFont("TNR-I", _os.path.join(_FDIR, "timesi.ttf")))
pdfmetrics.registerFont(TTFont("TNR-BI", _os.path.join(_FDIR, "timesbi.ttf")))
pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I",
                              boldItalic="TNR-BI")

S = ParagraphStyle("s", fontName="TNR", fontSize=14, leading=20, firstLineIndent=1.25*cm,
                   alignment=TA_JUSTIFY, spaceBefore=0, spaceAfter=0)
B = ParagraphStyle("b", parent=S, fontName="TNR-B", spaceBefore=12, spaceAfter=6,
                   firstLineIndent=1.25*cm, alignment=0)
B2 = ParagraphStyle("b2", parent=B, spaceBefore=8)
BC = ParagraphStyle("bc", parent=B, alignment=TA_CENTER, firstLineIndent=0)
TC = ParagraphStyle("tc", fontName="TNR", fontSize=12, leading=15, alignment=TA_CENTER)
TL = ParagraphStyle("tl", fontName="TNR", fontSize=12, leading=15, alignment=0)
TB = ParagraphStyle("tb", parent=TL, fontName="TNR-B")
TAB = ParagraphStyle("tab", fontName="TNR", fontSize=13, leading=16, alignment=0)


class TocLine(Flowable):
    """Строка содержания с точками-выноской: Название . . . . страница."""
    def __init__(self, text, page, width=15.5*cm, bold=False):
        Flowable.__init__(self)
        self.text, self.page, self.width, self.bold = text, str(page), width, bold
        self.height = 0.58*cm

    def wrap(self, aw, ah):
        return (self.width, self.height)

    def draw(self):
        c = self.canv
        c.setFont("TNR-B" if self.bold else "TNR", 14)
        c.drawString(0, 0, self.text)
        tw = c.stringWidth(self.text, "TNR-B" if self.bold else "TNR", 14)
        pw = c.stringWidth(self.page, "TNR", 14)

        c.setLineWidth(0.6)
        dots_end = self.width - pw - 8
        x = tw + 8
        while x < dots_end:
            c.circle(x, 0.08*cm, 0.35, stroke=0, fill=1)
            x += 1.6*mm
        c.drawString(self.width - pw, 0, self.page)


def esc(t):
    for a, b in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;")):
        t = t.replace(a, b)
    return t


def new_docx(discipline, theme, student, supervisor, code, docname):
    d = Document()
    st = d.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(14)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = st.paragraph_format
    pf.space_after = Pt(0); pf.space_before = Pt(0); pf.line_spacing = 1.5
    pf.first_line_indent = Cm(1.25)
    sec = d.sections[0]
    sec.page_width = Cm(21); sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3); sec.right_margin = Cm(1.5)
    sec.top_margin = Cm(2); sec.bottom_margin = Cm(2)
    sec.different_first_page_header_footer = False
    return d


def add_footer_pg(doc, n):
    sec = doc.sections[0]
    f = sec.footer
    p = f.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run(str(n) if n else "")
    run.font.name = "Times New Roman"; run.font.size = Pt(14)


def build_pdf(path, blocks, discipline, theme, student, supervisor, code, docname,
              page_offset=1, imgpages=None, tocsheet=True, pg_style="plain",
              scheme_imgs=None, numbers=True):
    """blocks: ("pb",)|("t",txt)|("tc",txt)|("tr",txt)|("h1",txt)|("h1c",txt)|
       ("h2",txt)|("p",txt)|("tocsheet",)|("toc",[...])|("imgtable",...)|
       ("schemes",key)|("note",txt)|("table",heads,rows,widths)|
       ("t3",labels,rows,widths,titles)|("vedtable",...)"""
    scheme_imgs = scheme_imgs or {}
    imgpages = imgpages or {}
    story = []
    state = {"n": None if tocsheet else 1}
    if not tocsheet:
        state["n"] = page_offset

    def pg():
        if tocsheet:
            return state["n"]
        return state["n"]

    for b in blocks:
        k = b[0]
        if k == "pb":
            story.append(PageBreak())
        elif k == "t":
            story.append(Paragraph(esc(b[1]), B))
        elif k == "tc":
            story.append(Paragraph(esc(b[1]), BC))
        elif k == "tr":
            story.append(Paragraph(esc(b[1]),
                                   ParagraphStyle("r", parent=B, alignment=2,
                                                  leading=15, spaceBefore=0)))
        elif k == "spz":
            story.append(Spacer(1, 7))
        elif k == "plb":
            story.append(Paragraph(esc(b[1]),
                                   ParagraphStyle("plb", parent=B, leading=15,
                                                  spaceBefore=4)))
        elif k == "h1":
            story.append(Paragraph(esc(b[1]), B))
        elif k == "h1c":
            story.append(Paragraph(esc(b[1]), BC))
        elif k == "h2":
            story.append(Paragraph(esc(b[1]), B2))
        elif k == "p":
            story.append(Paragraph(esc(b[1]), S))
        elif k == "pl":
            story.append(Paragraph(esc(b[1]),
                                   ParagraphStyle("pl", parent=S, leading=15,
                                                  firstLineIndent=0, spaceBefore=0)))
        elif k == "note":
            story.append(Paragraph(esc(b[1]),
                                   ParagraphStyle("n", parent=S, fontName="TNR-I")))
        elif k == "code":
            t = esc(b[1]).replace(" ", "&#160;").replace("\t", "&#160;&#160;&#160;&#160;")
            story.append(Paragraph(t, ParagraphStyle("c", fontName="MONO", fontSize=8.2,
                                                     leading=9.6, firstLineIndent=0)))
        elif k == "tocsheet":
            story.append(PageBreak())
            state["n"] = 1
        elif k == "toc":
            story.append(Paragraph("СОДЕРЖАНИЕ", BC))
            story.append(Spacer(1, 8))
            for text, page in b[1]:
                story.append(TocLine(text, page))
        elif k == "table":
            heads, rows, widths = b[1], b[2], b[3]
            data = [[Paragraph(esc(h), TC) for h in heads]]
            for r in rows:
                data.append([Paragraph(esc(str(x)), TC) for x in r])
            t = Table(data, colWidths=[w*cm for w in widths], repeatRows=1)
            t.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.7, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
            story.append(t)
        elif k == "t3":
            labels, rows, widths, titles = b[1], b[2], b[3], b[4]
            data = [[Paragraph(esc(labels[0]), TC), Paragraph(esc(labels[1]), TC),
                     Paragraph(esc(labels[2]), TC)]]
            for r in rows:
                data.append([Paragraph(esc(str(x)), TAB) for x in r])
            t = Table(data, colWidths=[w*cm for w in widths], repeatRows=1)
            t.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.7, colors.black),
                ("SPAN", (0, 0), (0, 0)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
            story.append(KeepTogether([Paragraph(esc(titles[0]),
                                       ParagraphStyle("tt", parent=TC, fontName="TNR-B")),
                                       t]))
        elif k == "imgtable":
            items, widths, legend = b[1], b[2], b[3]
            cells = []
            for key, cap in items:
                p = scheme_imgs[key]
                img = Image(p, width=widths[0]*cm*0.94,
                            height=widths[0]*cm*0.94*297/210)
                cells.append([img, Paragraph(esc(cap), TC)])
            t = Table([cells[0]], colWidths=[w*cm for w in widths])
            t.setStyle(TableStyle([("ALIGN", (0, 0), (0, 0), "CENTER"),
                                   ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                   ("TOPPADDING", (0, 0), (-1, -1), 2)]))
            story.append(t)
        elif k == "schemes":
            imgs = scheme_imgs[b[1]]
            for p in imgs:
                story.append(PageBreak())
                img = Image(p, width=16.0*cm, height=16.0*cm*297/210)
                img.hAlign = "CENTER"
                story.append(img)

    def on_page(canv, doc):
        if not numbers:
            return
        if tocsheet and doc.page == 1:
            return
        n = (doc.page - 1) if tocsheet else (doc.page - 1 + page_offset)
        canv.saveState()
        canv.setFont("TNR", 14)
        canv.drawString(15.5*cm, 1.0*cm, str(n))
        canv.restoreState()

    d = SimpleDocTemplate(path, pagesize=A4,
                          leftMargin=3*cm, rightMargin=1.5*cm,
                          topMargin=2*cm, bottomMargin=2*cm)
    d.build(story, onFirstPage=on_page, onLaterPages=on_page)


from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER


def build_docx(path, blocks, discipline, theme, student, supervisor, code, docname,
               imgpages=None, docx_pages=None, scheme_imgs=None):
    """Как build_pdf, но без вклеек схем (печатают из 3а/3б)."""
    imgpages = imgpages or {}
    scheme_imgs = scheme_imgs or {}
    docx_pages = docx_pages or {}
    d = new_docx(discipline, theme, student, supervisor, code, docname)

    def para(text, kind="p"):
        p = d.add_paragraph()
        if kind == "h1":
            p.paragraph_format.first_line_indent = Cm(1.25)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(text); r.bold = True
            p.paragraph_format.space_before = Pt(12)
        elif kind == "h1c":
            p.paragraph_format.first_line_indent = Cm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(text); r.bold = True
            p.paragraph_format.space_before = Pt(12)
        elif kind == "h2":
            p.paragraph_format.first_line_indent = Cm(1.25)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(text); r.bold = True
            p.paragraph_format.space_before = Pt(8)
        elif kind == "tr":
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            p.add_run(text)
        else:
            p.add_run(text)
        return p

    for b in blocks:
        k = b[0]
        if k == "pb":
            d.add_page_break()
        elif k in ("t",):
            para(b[1], "h1")
        elif k in ("tc", "h1c"):
            para(b[1], "h1c")
        elif k in ("tr",):
            para(b[1], "tr")
        elif k == "plb":
            p = d.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(b[1])
            r.bold = True
        elif k == "spz":
            pp = d.add_paragraph()
            pp.paragraph_format.space_after = Pt(0)
            pp.paragraph_format.line_spacing = 1.0
            pp.add_run("")
        elif k == "h1":
            para(b[1], "h1")
        elif k == "h2":
            para(b[1], "h2")
        elif k == "p":
            para(b[1])
        elif k == "note":
            para(b[1])
        elif k == "code":
            p = d.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(b[1])
            r.font.name = "Courier New"
            r.font.size = Pt(8)
        elif k == "toc":
            para("СОДЕРЖАНИЕ", "h1c")
            for text, page in b[1]:
                p = d.add_paragraph()
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.tab_stops.add_tab_stop(
                    Cm(15.2), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
                p.add_run("%s\t%s" % (text, page))
        elif k == "schemes":
            pass  # без вклеек в DOCX (печатают из 3а/3б)
        elif k == "table":
            heads, rows, widths = b[1], b[2], b[3]
            t = d.add_table(rows=1 + len(rows), cols=len(heads))
            t.style = "Table Grid"
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, h in enumerate(heads):
                c = t.cell(0, i); c.text = h
                c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                c.paragraphs[0].runs[0].bold = True
            for r_i, r in enumerate(rows):
                for c_i, val in enumerate(r):
                    t.cell(r_i + 1, c_i).text = str(val)
        elif k == "t3":
            labels, rows, widths, titles = b[1], b[2], b[3], b[4]
            para(titles[0], "h2")
            t = d.add_table(rows=1 + len(rows), cols=3)
            t.style = "Table Grid"
            for i, h in enumerate(labels):
                t.cell(0, i).text = h
                t.cell(0, i).paragraphs[0].runs[0].bold = True
            for r_i, r in enumerate(rows):
                for c_i, val in enumerate(r):
                    t.cell(r_i + 1, c_i).text = str(val)
    d.save(path)
    return d
