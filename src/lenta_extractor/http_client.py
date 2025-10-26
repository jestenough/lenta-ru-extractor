from __future__ import annotations

from typing import Protocol, Any, runtime_checkable

import asyncio, json, random
import aiohttp

@runtime_checkable
class HttpClient(Protocol):
    async def get_text(self, url: str, timeout: int) -> str: ...
    async def get_json(self, url: str, timeout: int) -> dict[str, Any]: ...

class AioHttpClient:
    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._s = session

    async def get_text(self, url: str, timeout: int) -> str:
        try:
            async with self._s.get(url, timeout=timeout) as resp:
                if resp.status == 200:
                    return await resp.text()
        except Exception as e:
            return ""
        return ""

    async def get_json(self, url: str, timeout: int) -> dict[str, Any]:
        for attempt in range(4):
            try:
                async with self._s.get(url, timeout=timeout) as resp:
                    txt = await resp.text()
                    if txt and txt.lstrip().startswith("{"):
                        return json.loads(txt)
            except Exception:
                await asyncio.sleep(0.6 * (attempt + 1) + random.random())
        return {}
