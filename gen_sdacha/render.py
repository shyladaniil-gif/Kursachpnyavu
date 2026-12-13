# -*- coding: utf-8 -*-
"""Block-model renderers: DOCX (python-docx) and PDF (reportlab)."""
def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

import os
from docx import Document
from docx.shared import Pt, Cm, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn

import matplotlib
MPF = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_RIGHT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, Flowable)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont("DejaVuSerif", os.path.join(MPF, "DejaVuSerif.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuSerif-Bold", os.path.join(MPF, "DejaVuSerif-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuSerif-Italic", os.path.join(MPF, "DejaVuSerif-Italic.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuSansMono", os.path.join(MPF, "DejaVuSansMono.ttf")))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("DejaVuSerif", normal="DejaVuSerif", bold="DejaVuSerif-Bold",
                   italic="DejaVuSerif-Italic", boldItalic="DejaVuSerif-Bold")

# ------------------------------------------------------------------ DOCX

def docx_base():
    d = Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin, sec.right_margin = Cm(3.0), Cm(1.5)
    sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)
    st = d.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(14)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = st.paragraph_format
    pf.line_spacing = Pt(18)
    pf.first_line_indent = Cm(1.25)
    pf.space_after = Pt(0)
    return d

def docx_footer_numbers(d, start=None):
    """Leave page numbering to Word (footer with PAGE field)."""
    for sec in d.sections:
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        fld = run._r
        from docx.oxml import OxmlElement
        f1 = OxmlElement('w:fldChar'); f1.set(qn('w:fldCharType'), 'begin')
        it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' PAGE '
        f2 = OxmlElement('w:fldChar'); f2.set(qn('w:fldCharType'), 'end')
        fld.append(f1); fld.append(it); fld.append(f2)

def _docx_run_font(run, name="Times New Roman", size=14, bold=False, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)

def render_docx(blocks, path, toc_pages=None, footer=True):
    """blocks: list of tuples.
       ('h1'|'h2'|'h3', text) ('p', text) ('center', text[, bold, size])
       ('table', rows, widths_cm) ('code', text[, size]) ('pb',)
       ('title_lines', [(text, bold, size), ...])"""
    d = docx_base()
    for b in blocks:
        kind = b[0]
        if kind == "pb":
            d.add_page_break()
        elif kind in ("h1", "h1c", "h2", "h3"):
            p = d.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = Pt(18)
            if kind == "h1c":
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(b[1])
            _docx_run_font(r, bold=True)
        elif kind == "p":
            p = d.add_paragraph()
            r = p.add_run(b[1])
            _docx_run_font(r)
        elif kind == "right":
            p = d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.first_line_indent = Cm(0)
            r = p.add_run(b[1])
            _docx_run_font(r)
        elif kind == "li":
            p = d.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0)
            r = p.add_run(b[1])
            _docx_run_font(r)
        elif kind == "center":
            p = d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            bold = b[2] if len(b) > 2 else False
            size = b[3] if len(b) > 3 else 14
            r = p.add_run(b[1])
            _docx_run_font(r, size=size, bold=bold)
        elif kind == "title_lines":
            for txt, bold, size in b[1]:
                if txt == "":
                    d.add_paragraph()
                    continue
                p = d.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.line_spacing = 1.0
                r = p.add_run(txt)
                _docx_run_font(r, size=size, bold=bold)
        elif kind == "table":
            rows, widths = b[1], b[2]
            border = b[3] if len(b) > 3 else True
            t = d.add_table(rows=len(rows), cols=len(rows[0]))
            t.style = "Table Grid"
            for i, row in enumerate(rows):
                for j, cell in enumerate(row):
                    c = t.cell(i, j)
                    c.text = ""
                    p = c.paragraphs[0]
                    p.paragraph_format.first_line_indent = Cm(0)
                    p.paragraph_format.line_spacing = 1.0
                    r = p.add_run(str(cell))
                    _docx_run_font(r, size=12)
                    if widths:
                        c.width = Cm(widths[j])
        elif kind == "code":
            size = b[2] if len(b) > 2 else 9
            p = d.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(b[1])
            _docx_run_font(r, name="Courier New", size=size)
        elif kind == "imgpage":
            p = d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            p.add_run().add_picture(b[1], width=Cm(16.5))
        elif kind == "raw":
            try:
                vals = b[1]._cellvalues
            except Exception:
                continue
            rows = [[getattr(c, "text", str(c)).replace("<br/>", " ") for c in r] for r in vals]
            ncols = max(len(r) for r in rows)
            tt = d.add_table(rows=len(rows), cols=ncols)
            tt.style = "Table Grid"
            for i, r in enumerate(rows):
                for j, c in enumerate(r):
                    run = tt.cell(i, j).paragraphs[0].add_run(c)
                    _docx_run_font(run, size=8)
        elif kind == "spacer":
            d.add_paragraph()
    if footer:
        docx_footer_numbers(d)
    d.save(path)

# ------------------------------------------------------------------ PDF

class HR(Flowable):
    def __init__(self, w):
        Flowable.__init__(self); self.w = w
    def wrap(self, *a): return (self.w, 2)
    def draw(self):
        self.canv.line(0, 0, self.w, 0)

def pdf_styles():
    body = ParagraphStyle("body", fontName="DejaVuSerif", fontSize=13, leading=18,
                          alignment=TA_JUSTIFY, firstLineIndent=12.5*mm,
                          spaceAfter=0)
    h1 = ParagraphStyle("h1", fontName="DejaVuSerif-Bold", fontSize=13.5, leading=18,
                        alignment=0, spaceBefore=0, spaceAfter=6, firstLineIndent=0)
    h1c = ParagraphStyle("h1c", parent=h1, alignment=TA_CENTER)
    h2 = ParagraphStyle("h2", fontName="DejaVuSerif-Bold", fontSize=13, leading=20,
                        alignment=TA_CENTER if False else 0, spaceBefore=6, spaceAfter=4)
    h3 = ParagraphStyle("h3", fontName="DejaVuSerif-Bold", fontSize=12.5, leading=19,
                        alignment=0, spaceBefore=6, spaceAfter=3)
    li = ParagraphStyle("li", parent=body, firstLineIndent=0)
    center = ParagraphStyle("center", parent=body, alignment=TA_CENTER, firstLineIndent=0)
    code = ParagraphStyle("code", fontName="DejaVuSansMono", fontSize=8, leading=9.6,
                          firstLineIndent=0, spaceAfter=0)
    small = ParagraphStyle("small", parent=body, fontSize=11, leading=15)
    return dict(body=body, h1=h1, h1c=h1c, h2=h2, h3=h3, li=li, center=center, code=code, small=small)

def render_pdf(blocks, path, toc_pages=None, page_offset=0):
    """page_offset: сквозной номер первого листа (титул+задание = 3)."""
    S = pdf_styles()
    PW, PH = A4
    LM, RM, TM, BM = 30*mm, 15*mm, 20*mm, 20*mm
    story = []
    marks = {}   # label -> page number (filled in pass 2 from returned info)

    class Mark(Flowable):
        def __init__(self, label):
            Flowable.__init__(self); self.label = label
        def wrap(self, *a): return (0, 0)
        def draw(self):
            marks[self.label] = self.canv.getPageNumber()

    class MarkedParagraph(Paragraph):
        def __init__(self, text, style, label):
            Paragraph.__init__(self, text, style)
            self._label = label
        def draw(self):
            Paragraph.draw(self)
            marks[self._label] = self.canv.getPageNumber()

    def esc(t):
        return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

    for b in blocks:
        kind = b[0]
        if kind == "pb":
            story.append(PageBreak())
        elif kind == "tocmark":
            story.append(Mark(b[1]))
        elif kind in ("h1", "h1c", "h2", "h3"):
            if len(b) > 2 and b[2]:
                story.append(MarkedParagraph(esc(b[1]), S[kind], b[2]))
            else:
                story.append(Paragraph(esc(b[1]), S[kind]))
        elif kind == "p":
            story.append(Paragraph(esc(b[1]), S["body"]))
        elif kind == "li":
            story.append(Paragraph(esc(b[1]), S["li"]))
        elif kind == "right":
            st = ParagraphStyle("r2", parent=S["body"], alignment=TA_RIGHT, firstLineIndent=0)
            story.append(Paragraph(esc(b[1]), st))
        elif kind == "center":
            st = ParagraphStyle("c2", parent=S["center"],
                                fontName="DejaVuSerif-Bold" if (len(b) > 2 and b[2]) else "DejaVuSerif",
                                fontSize=b[3] if len(b) > 3 else 12.5)
            story.append(Paragraph(esc(b[1]), st))
        elif kind == "title_lines":
            for txt, bold, size in b[1]:
                if txt == "":
                    story.append(Spacer(1, 6*mm))
                    continue
                st = ParagraphStyle("tl", parent=S["center"],
                                    fontName="DejaVuSerif-Bold" if bold else "DejaVuSerif",
                                    fontSize=size, leading=size*1.35)
                story.append(Paragraph(esc(txt), st))
        elif kind == "table":
            rows, widths = b[1], b[2]
            border = b[3] if len(b) > 3 else True
            data = [[Paragraph(esc(str(c)), S["small"]) for c in row] for row in rows]
            w = [x*10*mm for x in widths] if widths else None
            t = Table(data, colWidths=w, repeatRows=0)
            t.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, (0, 0, 0)) if border else ("GRID", (0, 0), (-1, -1), 0, (0, 0, 0)),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2*mm),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2*mm),
                ("TOPPADDING", (0, 0), (-1, -1), 1.2*mm),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2*mm),
            ]))
            story.append(t)
        elif kind == "code":
            size = b[2] if len(b) > 2 else 8
            st = ParagraphStyle("code2", parent=S["code"], fontSize=size, leading=size*1.2)
            story.append(Paragraph(esc(b[1]).replace(" ", "&nbsp;"), st))
        elif kind == "imgpage":
            from reportlab.platypus import Image as RLImage
            from reportlab.lib.utils import ImageReader
            iw, ih = ImageReader(b[1]).getSize()
            w = 165*mm
            h = w * ih / iw
            if h > 250*mm:
                h = 250*mm
                w = h * iw / ih
            story.append(RLImage(b[1], width=w, height=h))
            story.append(Spacer(1, 2*mm))
        elif kind == "raw":
            story.append(b[1])
        elif kind == "spacer":
            story.append(Spacer(1, 4*mm))

    def footer(canvas, doc):
        if page_offset is None:
            return
        canvas.saveState()
        canvas.setFont("DejaVuSerif", 12)
        canvas.drawRightString(PW - 15*mm, 10*mm, str(canvas.getPageNumber() + page_offset))
        canvas.restoreState()

    doc = SimpleDocTemplate(path, pagesize=A4,
                            leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return marks
