"""Word (.docx) 导出：保留刊名斜体与作者加粗。"""
from __future__ import annotations

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from .formatter import split_styles


def to_docx(path: str, lines: list[str], font_cn: str = "宋体",
            font_en: str = "Times New Roman", size: float = 10.5,
            hanging_indent: bool = True) -> str:
    doc = Document()
    for s in doc.sections:
        s.page_width = Cm(21.0)          # A4，python-docx 默认是 Letter
        s.page_height = Cm(29.7)
        s.top_margin = Cm(2.54)
        s.bottom_margin = Cm(2.54)
        s.left_margin = Cm(3.0)
        s.right_margin = Cm(3.0)

    normal = doc.styles["Normal"]
    normal.font.name = font_en
    normal.font.size = Pt(size)
    normal.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), font_cn)

    for line in lines:
        p = doc.add_paragraph()
        fmt = p.paragraph_format
        fmt.space_before = Pt(0)
        fmt.space_after = Pt(3)
        fmt.line_spacing = 1.3
        fmt.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if hanging_indent:
            fmt.left_indent = Cm(0.74)
            fmt.first_line_indent = Cm(-0.74)
        for text, italic, bold in split_styles(line):
            if not text:
                continue
            run = p.add_run(text)
            run.italic = bool(italic)
            run.bold = bool(bold)
            run.font.name = font_en
            run.font.size = Pt(size)
            rpr = run._element.get_or_add_rPr()
            rpr.get_or_add_rFonts().set(qn("w:eastAsia"), font_cn)
    doc.save(path)
    return path
