import re
from lenta_extractor.parsing import windows_by_word

def test_windows_center_prev_next():
    paras = [{"title": "t", "sentences": ["prev", "target word here", "next"]}]
    wins = windows_by_word(paras, re.compile(r"\bword\b", re.I))
    assert len(wins) == 1
    assert wins[0]["sents"] == ["prev", "target word here", "next"]

def test_windows_edges():
    paras = [{"title": "", "sentences": ["word start", "middle", "end word"]}]
    wins = windows_by_word(paras, re.compile(r"\bword\b", re.I))
    # two hits, each window should have up to 2-3 sentences
    assert len(wins) == 2
    assert "word start" in wins[0]["sents"][0] or "word start" in wins[0]["sents"]
    assert "end word" in wins[1]["sents"][-1]
