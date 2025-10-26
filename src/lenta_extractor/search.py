from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlencode, quote

import asyncio, math, sys
import aiohttp

from .config import BASE_SEARCH_URL, JSON_HEADERS, SearchParams
from .http_client import AioHttpClient

@dataclass(frozen=True)
class SearchResult:
    total: int
    urls: list[str]

def _make_search_url(p: SearchParams, offset: int) -> tuple[str, str]:
    ref = f"https://lenta.ru/search?query={quote(p.query)}"
    params = {
        "query": p.query,
        "from": offset,
        "size": p.size,
        "sort": 2,
        "title_only": 0,
        "domain": 1,
        "modified,format": "yyyy-MM-dd",
        "modified,from": p.date_from,
        "modified,to": p.date_to,
    }
    return f"{BASE_SEARCH_URL}?{urlencode(params, safe=',')}", ref

class SearchService:
    def __init__(self, timeout: int = 20, concurrency: int = 10) -> None:
        self.timeout = timeout
        self.concurrency = concurrency

    async def search(self, p: SearchParams):
        async with aiohttp.ClientSession(headers=JSON_HEADERS) as s:
            client = AioHttpClient(s)
            url0, ref = _make_search_url(p, 0)
            s.headers["Referer"] = ref
            first = await client.get_json(url0, timeout=self.timeout)
            matches = first.get("matches") or []
            total = int(first.get("total_found") or first.get("total") or len(matches))
            pages = max(1, math.ceil(total / p.size)) if total else 1

            urls: list[str] = [m["url"] for m in matches if m.get("url")]
            print(f"Всего: {total} | страниц ≈ {pages} | size={p.size}")
            done = 1
            sys.stdout.write(f"\rСтраниц: {done}/{pages} | Ссылок: {len(urls)}"); sys.stdout.flush()

            sem = asyncio.Semaphore(self.concurrency)

            async def fetch_page(offset: int) -> list[str]:
                url, _ = _make_search_url(p, offset)
                async with sem:
                    data = await client.get_json(url, timeout=self.timeout)
                ms = data.get("matches") or []
                return [m["url"] for m in ms if m.get("url")]

            tasks = [asyncio.create_task(fetch_page(i * p.size)) for i in range(1, pages)]
            for fut in asyncio.as_completed(tasks):
                got = await fut
                urls.extend(got)
                done += 1
                sys.stdout.write(f"\rСтраниц: {done}/{pages} | Ссылок: {len(urls)}"); sys.stdout.flush()

        uniq = sorted(set(urls))
        print(f"\nГотово. Уникальных ссылок: {len(uniq)}")
        return SearchResult(total=total, urls=uniq)
