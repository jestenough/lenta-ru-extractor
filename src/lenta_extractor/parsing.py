from __future__ import annotations

import re, json, datetime as _dt
from urllib.parse import urlsplit, urlunsplit

from razdel import sentenize

_RX_TAGS_JS = re.compile(r"(?is)<script.*?>.*?</script>")
_RX_TAGS_CSS = re.compile(r"(?is)<style.*?>.*?</style>")
_RX_TAGS = re.compile(r"(?is)<[^>]+>")
_RX_SPACE = re.compile(r"\s+")

_RU_MONTHS = {
    "января": 1,
    "февраля": 2,
    "марта": 3,
    "апреля": 4,
    "мая": 5,
    "июня": 6,
    "июля": 7,
    "августа": 8,
    "сентября": 9,
    "октября": 10,
    "ноября": 11,
    "декабря": 12
}

def to_amp(url: str) -> str:
    parts = list(urlsplit(url))
    if not parts[2].endswith("/"):
        parts[2] += "/"
    parts[2] += "amp/"
    return urlunsplit(parts)

def normalize_spaces(text: str) -> str:
    s = text.replace("\xa0", " ").strip()
    s = re.sub(r"\s{2,}", " ", s)
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    s = re.sub(r"([,.;:!?])(\S)", r"\1 \2", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s

def strip_tags(html: str) -> str:
    html = re.sub(r"(?is)<script.*?>.*?</script>", "", html)
    html = re.sub(r"(?is)<style.*?>.*?</style>", "", html)
    html = re.sub(r"(?is)<[^>]+>", "", html)
    html = re.sub(r"\s+", " ", html)
    return html.strip()

def _iso_to_ddmmyyyy(s: str) -> str:
    try:
        d = s.split("T", 1)[0]
        y, m, day = map(int, d.split("-"))
        return f"{day:02d}.{m:02d}.{y:04d}"
    except Exception:
        return ""

def _ru_human_to_ddmmyyyy(s: str) -> str:
    m = re.search(r"(\d{1,2})\s+([А-Яа-яё]+)\s+(\d{4})", s)
    if not m:
        return ""
    day = int(m.group(1))
    mon = _RU_MONTHS.get(m.group(2).lower())
    year = int(m.group(3))
    if not mon:
        return ""
    try:
        d = _dt.date(year, mon, day)
        return f"{d.day:02d}-{d.month:02d}-{d.year:04d}"
    except ValueError:
        return ""

def normalize_date_ddmmyyyy(raw: str) -> str:
    return _iso_to_ddmmyyyy(raw) or _ru_human_to_ddmmyyyy(raw) or ""

def extract_date(html: str) -> str:
    m = re.search(r'(?is)id=["\']json-topic-info["\'][^>]*>\s*({.*?})\s*<', html)
    if m:
        try:
            d = json.loads(m.group(1))
            for k in ("datePublished", "dateCreated", "dateUpdated"):
                if k in d:
                    nd = normalize_date_ddmmyyyy(d[k])
                    if nd:
                        return nd
        except Exception:
            pass
    m = re.search(
        r'(?is)<meta[^>]+(?:itemprop|property)=["\']datePublished["\'][^>]*content=["\']([^"\']+)',
        html,
    )
    if m:
        nd = normalize_date_ddmmyyyy(m.group(1))
        if nd:
            return nd
    m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', html)
    if m:
        nd = normalize_date_ddmmyyyy(m.group(1))
        if nd:
            return nd
    m = re.search(r'(\d{2}:\d{2},\s*\d{1,2}\s+[А-Яа-яё]+?\s+\d{4})', html)
    if m:
        nd = normalize_date_ddmmyyyy(m.group(1))
        if nd:
            return nd
    return ""

def extract_title(html: str) -> str:
    m = re.search(r'(?is)<meta[^>]+property=["\']ogTitle["\'][^>]+content=["\']([^"\']+)', html)
    if not m:
        m = re.search(r'(?is)<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)', html)
    if m:
        return m.group(1).strip()
    m = re.search(r'"ogTitle"\s*:\s*"([^"]+)"', html)
    if m:
        return m.group(1).strip()
    m = re.search(r"(?is)<title>(.*?)</title>", html)
    return normalize_spaces(strip_tags(m.group(1))) if m else ""

def extract_paragraphs_with_titles(html: str) -> list[dict]:
    m = re.search(r'id="articleBody_[^"]*"(.*?)</div>\s*</div>', html, re.S)
    scope = m.group(1) if m else html

    blocks = re.findall(r"(?is)<(h[2-4]|p)[^>]*>(.*?)</\1>", scope)
    paras: list[dict] = []
    current_title = ""

    for tag, inner in blocks:
        txt = normalize_spaces(strip_tags(inner))
        if not txt:
            continue
        if tag.lower().startswith("h"):
            current_title = txt
            continue
        if re.match(r"^(Фото|Видео|Читайте также|Подпишитесь на канал)\b", txt):
            continue

        sents: list[str] = []
        for s in sentenize(txt):
            sent = normalize_spaces(s.text)
            if not sent:
                continue
            if len(sent) > 500:
                for sub in re.split(r"[;—]", sent):
                    sub = normalize_spaces(sub)
                    if sub:
                        sents.append(sub)
            else:
                sents.append(sent)
        if sents:
            paras.append({"title": current_title, "sentences": sents})
    return paras

def windows_by_word(
    paras: list[dict],
    word_rx: re.Pattern,
    exclude_rx: re.Pattern | None = None,
    pre_n: int = 1,
    post_n: int = 1,
) -> list[dict]:
    wins: list[dict] = []
    pre_n = max(0, int(pre_n))
    post_n = max(0, int(post_n))

    for block in paras:
        sents = block["sentences"]
        n = len(sents)
        for i, s in enumerate(sents):
            if word_rx.search(s) and (not exclude_rx or not exclude_rx.search(s)):
                start = max(0, i - pre_n)
                end = min(n, i + post_n + 1)  # slice exclusive
                wins.append({"title": block["title"], "sents": sents[start:end]})
    return wins
