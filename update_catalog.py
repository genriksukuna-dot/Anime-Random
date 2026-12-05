#!/usr/bin/env python3
"""Build a static Shikimori catalogue for GitHub Pages.

The browser must not call Shikimori directly: this script runs in GitHub Actions
and sends the application User-Agent required by Shikimori's API policy.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://shikimori.io/api/animes"
APP_NAME = "AnimeArchive/3.1 (https://github.com/genriksukuna-dot/Anime-Random)"
TARGET = 1000
PAGE_SIZE = 50
OUT = Path("catalog.json")


def request_page(page: int) -> list[dict]:
    params = urlencode({
        "limit": PAGE_SIZE,
        "order": "ranked",
        "page": page,
        "censored": "true",
    })
    request = Request(
        f"{API}?{params}",
        headers={"Accept": "application/json", "User-Agent": APP_NAME},
        method="GET",
    )

    for attempt in range(6):
        try:
            with urlopen(request, timeout=35) as response:
                if response.status != 200:
                    raise RuntimeError(f"Shikimori вернул HTTP {response.status}")
                payload = json.loads(response.read().decode("utf-8"))
            if not isinstance(payload, list):
                raise RuntimeError(f"Страница {page}: API вернул не массив JSON")
            return payload
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 5:
                detail = exc.read().decode("utf-8", "replace")[:400]
                raise RuntimeError(f"Shikimori HTTP {exc.code}: {detail}") from exc
            retry_after = exc.headers.get("Retry-After", "")
            try:
                delay = max(2.0, float(retry_after))
            except (TypeError, ValueError):
                delay = min(30.0, 2.0 ** (attempt + 1))
            print(f"HTTP {exc.code}; повтор через {delay:g} сек.", flush=True)
            time.sleep(delay)
        except URLError as exc:
            if attempt == 5:
                raise RuntimeError(f"Сетевая ошибка при запросе страницы {page}: {exc}") from exc
            delay = min(30.0, 2.0 ** (attempt + 1))
            print(f"Сетевая ошибка; повтор через {delay:g} сек.", flush=True)
            time.sleep(delay)
    raise RuntimeError(f"Не удалось получить страницу {page}")


def is_allowed(anime: dict) -> bool:
    if str(anime.get("rating", "")).lower() == "rx":
        return False
    for genre in anime.get("genres") or []:
        names = " ".join(str(genre.get(k, "")) for k in ("name", "russian")).lower()
        if "hentai" in names or "хентай" in names:
            return False
    return True


def main() -> None:
    collected: list[dict] = []
    seen: set[str] = set()
    pages = (TARGET + PAGE_SIZE - 1) // PAGE_SIZE

    for page in range(1, pages + 1):
        batch = request_page(page)
        if not batch:
            break
        for anime in batch:
            if not isinstance(anime, dict) or not is_allowed(anime):
                continue
            anime_id = str(anime.get("id", ""))
            if not anime_id or anime_id in seen:
                continue
            seen.add(anime_id)
            collected.append(anime)
            if len(collected) >= TARGET:
                break
        print(f"Страница {page}/{pages}: собрано {len(collected)} / {TARGET}", flush=True)
        if len(collected) >= TARGET or len(batch) < PAGE_SIZE:
            break
        if page < pages:
            # Stay comfortably below the published Shikimori API rate limits.
            time.sleep(1.1)

    if not collected:
        raise RuntimeError("Shikimori вернул пустой каталог; существующий catalog.json не заменён")

    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(collected, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    temp.replace(OUT)
    print(f"Готово: записано {len(collected)} аниме в {OUT}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ОШИБКА: {error}", file=sys.stderr)
        raise
