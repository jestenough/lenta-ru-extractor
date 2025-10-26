from lenta_extractor.parsing import normalize_date_ddmmyyyy, extract_date, extract_title

def test_normalize_date_iso_and_ru():
    assert normalize_date_ddmmyyyy("2024-12-31T23:59:59+03:00").startswith("31.12.2024")

def test_extract_title_fallback():
    html = "<title>  Hello   World </title>"
    assert extract_title(html) == "Hello World"

def test_extract_date_fallbacks():
    html1 = '<div id="json-topic-info">{"datePublished":"2024-04-05T10:00:00+03:00"}</div>'
    html2 = '<meta itemprop="datePublished" content="2024-04-05T10:00:00+03:00">'

    assert extract_date(html1).endswith(".2024") or extract_date(html1).endswith("-2024")
    assert extract_date(html2).endswith(".2024") or extract_date(html2).endswith("-2024")
