"""Minimal IEEE-conference-style two-column layout for reportlab.

US Letter, 0.75in top / 1in bottom / 0.625in side margins, two 3.5in columns
with a 0.25in gap, 10pt Times body, title block spanning both columns on the
first page. Mirrors the geometry of the IEEE conference LaTeX template.
"""
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether,
                                NextPageTemplate, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle, FrameBreak)

PW, PH = letter
LM = RM = 0.625 * inch
TM = 0.75 * inch
BM = 1.0 * inch
GAP = 0.25 * inch
COLW = (PW - LM - RM - GAP) / 2
TITLE_H = 2.05 * inch

body = ParagraphStyle("body", fontName="Times-Roman", fontSize=10,
                      leading=11.6, alignment=TA_JUSTIFY, firstLineIndent=10,
                      spaceAfter=0)
body0 = ParagraphStyle("body0", parent=body, firstLineIndent=0)
abstract = ParagraphStyle("abs", fontName="Times-Bold", fontSize=9,
                          leading=10.4, alignment=TA_JUSTIFY, spaceAfter=4)
title = ParagraphStyle("title", fontName="Times-Roman", fontSize=22,
                       leading=26, alignment=TA_CENTER, spaceAfter=10)
author = ParagraphStyle("author", fontName="Times-Roman", fontSize=10,
                        leading=12, alignment=TA_CENTER)
sec = ParagraphStyle("sec", fontName="Times-Roman", fontSize=10, leading=12,
                     alignment=TA_CENTER, spaceBefore=8, spaceAfter=4)
subsec = ParagraphStyle("subsec", fontName="Times-Italic", fontSize=10,
                        leading=12, spaceBefore=5, spaceAfter=2)
cap = ParagraphStyle("cap", fontName="Times-Roman", fontSize=8, leading=9.4,
                     alignment=TA_JUSTIFY, spaceBefore=2, spaceAfter=7)
tcap = ParagraphStyle("tcap", fontName="Times-Roman", fontSize=8,
                      leading=9.4, alignment=TA_CENTER, spaceBefore=4,
                      spaceAfter=3)
cell = ParagraphStyle("cell", fontName="Times-Roman", fontSize=7.5,
                      leading=8.6, alignment=TA_CENTER)
cell_l = ParagraphStyle("cell_l", parent=cell, alignment=TA_LEFT)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Times-Bold")
ref = ParagraphStyle("ref", fontName="Times-Roman", fontSize=8, leading=9.4,
                     leftIndent=16, firstLineIndent=-16, alignment=TA_JUSTIFY,
                     spaceAfter=1.5)
code = ParagraphStyle("code", fontName="Courier", fontSize=7.4, leading=8.6,
                      leftIndent=4, spaceBefore=2, spaceAfter=4)

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


def section(n, text):
    # IEEE: centered, Roman numeral, small caps -> emulate with upper case.
    first, rest = text[0], text[1:]
    return Paragraph(
        f"{ROMAN[n - 1]}. {first.upper()}<font size=8>{rest.upper()}</font>",
        sec)


def subsection(letter_, text):
    return Paragraph(f"{letter_}. {text}", subsec)


def P(text, first=True):
    return Paragraph(text, body if first else body0)


def figure(path, caption_html, width=COLW):
    from PIL import Image as PILImage
    w, h = PILImage.open(path).size
    img = Image(path, width=width, height=width * h / w)
    return KeepTogether([Spacer(1, 3), img, Paragraph(caption_html, cap)])


def table(caption_html, rows, widths, left_cols=(0,), bold_rows=()):
    data = []
    for i, r in enumerate(rows):
        line = []
        for j, c in enumerate(r):
            st = cellb if i == 0 or i in bold_rows else (
                cell_l if j in left_cols else cell)
            line.append(Paragraph(str(c), st))
        data.append(line)
    t = Table(data, colWidths=widths, hAlign="CENTER")
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.8, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 0.8, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 1.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2)]))
    return KeepTogether([Paragraph(caption_html, tcap), t, Spacer(1, 6)])


def build(out_path, title_flow, body_flow, meta_title):
    doc = BaseDocTemplate(out_path, pagesize=letter, leftMargin=LM,
                          rightMargin=RM, topMargin=TM, bottomMargin=BM,
                          title=meta_title, author="ECE 462/562 Project Group")
    col_h1 = PH - TM - BM - TITLE_H
    first = PageTemplate(id="first", frames=[
        Frame(LM, PH - TM - TITLE_H, PW - LM - RM, TITLE_H, id="title",
              leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
        Frame(LM, BM, COLW, col_h1, id="c1", leftPadding=0, rightPadding=0,
              topPadding=0, bottomPadding=0),
        Frame(LM + COLW + GAP, BM, COLW, col_h1, id="c2", leftPadding=0,
              rightPadding=0, topPadding=0, bottomPadding=0)],
        onPage=_page_no)
    later = PageTemplate(id="later", frames=[
        Frame(LM, BM, COLW, PH - TM - BM, id="l1", leftPadding=0,
              rightPadding=0, topPadding=0, bottomPadding=0),
        Frame(LM + COLW + GAP, BM, COLW, PH - TM - BM, id="l2",
              leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)],
        onPage=_page_no)
    doc.addPageTemplates([first, later])
    story = list(title_flow) + [FrameBreak(), NextPageTemplate("later")] + \
        list(body_flow)
    doc.build(story)


def _page_no(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 8)
    canvas.drawCentredString(PW / 2, 0.55 * inch, str(doc.page))
    canvas.restoreState()
