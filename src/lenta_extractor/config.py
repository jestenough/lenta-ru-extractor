from __future__ import annotations

from dataclasses import dataclass

UA: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:143.0) Gecko/20100101 Firefox/143.0"
BASE_SEARCH_URL: str = "https://lenta.ru/search/v2/process"

DEFAULT_SIZE: int = 50
DEFAULT_CONCURRENCY: int = 10
DEFAULT_TIMEOUT: int = 25

JSON_HEADERS: dict = {
    "User-Agent": UA,
    "Accept": "application/json, text/plain, */*",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
}

HTML_HEADERS: dict = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ru,en;q=0.5",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
    "Referer": "https://lenta.ru/",
}

@dataclass(frozen=True)
class SearchParams:
    query: str
    date_from: str
    date_to: str
    size: int = DEFAULT_SIZE
