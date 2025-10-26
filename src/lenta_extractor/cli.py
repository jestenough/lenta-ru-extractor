from __future__ import annotations

import sys
from typing import TYPE_CHECKING

import argparse, asyncio
from pathlib import Path

from .config import SearchParams, DEFAULT_CONCURRENCY, DEFAULT_TIMEOUT
from .search import SearchService
from .extract import ExtractService

if TYPE_CHECKING:
    from .search import SearchResult

def _read_lines(path: Path) -> list[str]:
    if not path.exists():
        print(f"Ошибка: файл не найден: {path}", file=sys.stderr)
        print("Подсказка: укажите корректный путь к файлу со ссылками (одна ссылка на строку).", file=sys.stderr)
        raise SystemExit(2)
    try:
        return [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    except UnicodeDecodeError:
        return [l.strip() for l in path.read_text(encoding="cp1251").splitlines() if l.strip()]
    except Exception as e:
        print(f"Ошибка чтения файла {path}: {e}", file=sys.stderr)
        raise SystemExit(2)

def cmd_search(args):
    service: SearchService = SearchService(timeout=20, concurrency=args.concurrency)
    params: SearchParams = SearchParams(query=args.query, date_from=args.date_from, date_to=args.date_to, size=args.size)
    result: SearchResult = asyncio.run(service.search(params))

    Path(args.out).write_text("\n".join(result.urls), encoding="utf-8")
    print(f"Saved -> {args.out}")

def cmd_extract(args):
    links: list[str] = _read_lines(Path(args.links))
    service: ExtractService = ExtractService(timeout=args.timeout, concurrency=args.concurrency, amp=args.amp)
    asyncio.run(
        service.to_docx(
            links=links,
            word=args.word,
            outfile=args.out,
            exclude_rx=args.exclude,
            pre=args.pre,
            post=args.post,
        )
    )

def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="lenta-cli", description="Lenta.ru async search & extractor")
    sub = ap.add_subparsers(required=True)

    sp = sub.add_parser("search", help="Search links by query and date range")
    sp.add_argument("--query", required=True)
    sp.add_argument("--date-from", required=True)
    sp.add_argument("--date-to", required=True)
    sp.add_argument("--size", type=int, default=50)
    sp.add_argument("--concurrency", type=int, default=DEFAULT_CONCURRENCY)
    sp.add_argument("--out", default="lenta_links.txt")
    sp.set_defaults(func=cmd_search)

    ep = sub.add_parser("extract", help="Fetch pages and extract sentences into DOCX")
    ep.add_argument("--links", required=True, help="file with URLs (one per line)")
    ep.add_argument("--word", required=True, help="target word (regex word boundary applied)")
    ep.add_argument("--exclude", default=r"", help="exclude regex (optional)")
    ep.add_argument("--out", default="lenta_sentences.docx")
    ep.add_argument("--amp", action=argparse.BooleanOptionalAction, default=True)
    ep.add_argument("--concurrency", type=int, default=6)
    ep.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    ep.add_argument("--pre", type=int, default=1, help="sentences before match")
    ep.add_argument("--post", type=int, default=1, help="sentences after match")
    ep.set_defaults(func=cmd_extract)

    return ap

def app():
    ap = build_parser()
    args = ap.parse_args()
    args.func(args)
