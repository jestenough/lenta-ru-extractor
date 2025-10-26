from lenta_extractor.search import _make_search_url
from lenta_extractor.config import SearchParams

def test_make_url_comma_params():
    p = SearchParams(query="деревня", date_from="2024-01-01", date_to="2024-12-31", size=50)
    url, ref = _make_search_url(p, 0)
    assert "modified,from=2024-01-01" in url
    assert "modified,format=yyyy-MM-dd" in url
    assert "modified,to=2024-12-31" in url
    assert "query=" in url and "from=0" in url
    assert ref.startswith("https://lenta.ru/search?query=")
