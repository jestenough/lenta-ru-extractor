from lenta_extractor.extract import _make_sentence_matcher

def test_morph_matcher_basic():
    out = _make_sentence_matcher("деревня")
    has_match = out[0]
    assert has_match("В этих местах нет деревни.")
    assert has_match("Деревнями славятся окрестности.")
    assert has_match("деревни пустеют.")