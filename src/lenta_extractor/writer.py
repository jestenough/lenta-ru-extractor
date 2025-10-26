from __future__ import annotations

import re

from docx import Document
from docx.shared import Pt
from docx.oxml.shared import OxmlElement, qn

def add_hyperlink(paragraph, url: str, text: str):
    part = paragraph.part
    r_id = part.relate_to(
        url,
        reltype="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink"); hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rPr.append(u)
    color = OxmlElement("w:color"); color.set(qn("w:val"), "0000FF"); rPr.append(color)
    new_run.append(rPr)
    t = OxmlElement("w:t"); t.text = text
    new_run.append(t); hyperlink.append(new_run)
    paragraph._p.append(hyperlink)
    return paragraph

def add_highlighted_paragraph(doc: Document, text: str, rx_bold: re.Pattern):
    p = doc.add_paragraph()
    pos = 0
    for m in rx_bold.finditer(text):
        s, e = m.span()
        if s > pos:
            p.add_run(text[pos:s])
        run = p.add_run(text[s:e]); run.bold = True
        pos = e
    if pos < len(text):
        p.add_run(text[pos:])

def new_document() -> Document:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    return doc
