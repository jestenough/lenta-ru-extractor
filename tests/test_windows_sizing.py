import re

from lenta_extractor.parsing import windows_by_word

def test_window_sizes_pre_post():
    paras = [{"title": "", "sentences": ["s0", "s1 word", "s2", "s3", "s4"]}]
    rx = re.compile(r"\bword\b", re.I)

    w00 = windows_by_word(paras, rx, None, pre_n=0, post_n=0)[0]["sents"]
    assert w00 == ["s1 word"]

    w10 = windows_by_word(paras, rx, None, pre_n=1, post_n=0)[0]["sents"]
    assert w10 == ["s0", "s1 word"]

    w01 = windows_by_word(paras, rx, None, pre_n=0, post_n=1)[0]["sents"]
    assert w01 == ["s1 word", "s2"]

    w22 = windows_by_word(paras, rx, None, pre_n=2, post_n=2)[0]["sents"]

    assert w22 == ["s0", "s1 word", "s2", "s3"]
