import re
from lenta_extractor.parsing import normalize_spaces, strip_tags, to_amp

def test_normalize_spaces_basic():
    assert normalize_spaces("foo  ,  bar!") == "foo, bar!"
    assert normalize_spaces(" ( test ) ") == "( test )"

def test_strip_tags():
    html = "<div>a<b>b</b><script>bad()</script><style>x{}</style></div>"
    assert strip_tags(html) == "ab"

def test_to_amp_trailing_slash():
    u1 = "https://lenta.ru/news/2024/01/01"
    u2 = "https://lenta.ru/news/2024/01/01/"
    assert to_amp(u1).endswith("/amp/")
    assert to_amp(u2).endswith("/amp/")
