from pathlib import Path
import re
from docx import Document
from lenta_extractor.writer import new_document, add_highlighted_paragraph

def test_writer_highlight_and_save(tmp_path: Path):
    doc = new_document()
    add_highlighted_paragraph(doc, "foo bar baz", re.compile(r"bar"))
    out = tmp_path / "out.docx"
    doc.save(out)
    assert out.exists() and out.stat().st_size > 1024
