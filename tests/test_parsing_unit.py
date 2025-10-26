import re
from lenta_extractor.parsing import normalize_date_ddmmyyyy, extract_title, windows_by_word

def test_normalize_date():
    assert normalize_date_ddmmyyyy("2024-01-15T12:00:00+03:00").startswith("15.01.2024")
    assert normalize_date_ddmmyyyy("15 января 2024") in {"15-1-2024","15-01-2024"}

def test_extract_title():
    html = '<meta property="ogTitle" content="Заголовок"><title>fallback</title>'
    assert extract_title(html) == "Заголовок"

def test_windows_by_word():
    paras = [{"title": "", "sentences": ["a b", "foo деревня bar", "c d"]}]
    wins = windows_by_word(paras, word_rx=re.compile("деревня", re.IGNORECASE))
    assert len(wins) == 1
