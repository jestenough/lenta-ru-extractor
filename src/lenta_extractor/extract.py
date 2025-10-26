from __future__ import annotations

from typing import Iterable

import asyncio, random, sys, re
import aiohttp
import pymorphy3
from razdel import tokenize

from .config import HTML_HEADERS, DEFAULT_CONCURRENCY, DEFAULT_TIMEOUT
from .http_client import AioHttpClient
from .writer import new_document, add_hyperlink, add_highlighted_paragraph
from .parsing import (
    to_amp,
    extract_date,
    extract_title,
    extract_paragraphs_with_titles,
)

_morph = pymorphy3.MorphAnalyzer()

def _make_sentence_matcher(word: str, *, case_sensitive: bool = False):
    target_lemma = _morph.parse(word)[0].normal_form
    highlight_rx = re.compile(re.escape(word), 0 if case_sensitive else re.IGNORECASE)

    def has_match(text: str) -> bool:
        for tok in tokenize(text):
            t = tok.text
            if not t or t.isspace():
                continue
            if _morph.parse(t)[0].normal_form == target_lemma:
                return True
        return False

    return has_match, highlight_rx, target_lemma

class ExtractService:
    def __init__(self, timeout: int = DEFAULT_TIMEOUT, concurrency: int = DEFAULT_CONCURRENCY, amp: bool = True) -> None:
        self.timeout = timeout
        self.concurrency = concurrency
        self.amp = amp

    async def _process_one(self, client: AioHttpClient, url: str):
        order = [to_amp(url), url] if self.amp else [url]
        html, used = "", url
        for u in order:
            txt: str | None = await client.get_text(u, timeout=self.timeout)
            if txt:
                html, used = txt, u
                break
            await asyncio.sleep(0.2 + random.random() * 0.3)
        if not html:
            return None

        dt: str = extract_date(html)
        title: str = extract_title(html) or used
        paras: list[dict] = extract_paragraphs_with_titles(html)
        return dt, used, title, paras

    async def to_docx(
        self,
        links: Iterable[str],
        word: str,
        outfile: str,
        exclude_rx: str | None = None,
        pre: int = 1,
        post: int = 1,
    ) -> None:
        urls: list[str] = [u.strip() for u in links if u.strip().startswith("http")]
        if not urls:
            print("Нет входных ссылок"); return

        has_match, fallback_highlight_rx, target_lemma = _make_sentence_matcher(word, case_sensitive=False)
        ex_rx: re.Pattern[str] | None = re.compile(exclude_rx, re.IGNORECASE) if exclude_rx else None

        doc = new_document()
        sem = asyncio.Semaphore(self.concurrency)
        async with aiohttp.ClientSession(headers=HTML_HEADERS) as s:
            client = AioHttpClient(s)

            async def worker(u: str):
                async with sem:
                    return await self._process_one(client, u)

            tasks = [asyncio.create_task(worker(u)) for u in urls]
            done = 0
            for fut in asyncio.as_completed(tasks):
                res = await fut
                done += 1
                sys.stdout.write(f"\rParsed: {done}/{len(urls)}"); sys.stdout.flush()
                if not res:
                    continue
                dt, used, title, paras = res

                wins: list[dict] = []
                for block in paras:
                    sents = block["sentences"]
                    n = len(sents)
                    for i, s in enumerate(sents):
                        if ex_rx and ex_rx.search(s):
                            continue
                        if has_match(s):
                            start = max(0, i - pre)
                            end = min(n, i + post + 1)
                            wins.append({"title": block["title"], "sents": sents[start:end]})

                if not wins:
                    continue

                hp = doc.add_paragraph(style="Heading 2")
                if dt:
                    hp.add_run(dt); hp.add_run(" — ")
                add_hyperlink(hp, used, title)

                current_title = None
                for w in wins:
                    if w["title"] != current_title:
                        current_title = w["title"]
                        doc.add_paragraph(current_title if current_title else "(без заголовка)", style="Heading 3")

                    block_text = " ".join(w["sents"]).strip()

                    forms: list[str] = []
                    for tok in tokenize(block_text):
                        t = tok.text
                        if not t or t.isspace():
                            continue
                        try:
                            if _morph.parse(t)[0].normal_form == target_lemma:
                                forms.append(t)
                        except Exception:
                            continue
                    if forms:
                        rx = re.compile(
                            r"\b(" + "|".join(sorted(set(map(re.escape, forms)), key=len, reverse=True)) + r")\b",
                            re.IGNORECASE,
                        )
                    else:
                        rx = fallback_highlight_rx

                    add_highlighted_paragraph(doc, block_text, rx)
                    doc.add_paragraph()

        doc.save(outfile)
        print(f"\nOK -> {outfile}")
