import asyncio
from pathlib import Path
from lenta_extractor.extract import ExtractService

def test_extract_smoke(tmp_path: Path):
    svc = ExtractService()
    asyncio.run(svc.to_docx(links=["http://bad"], word="деревня", outfile=tmp_path/"out.docx", exclude_rx=None))
