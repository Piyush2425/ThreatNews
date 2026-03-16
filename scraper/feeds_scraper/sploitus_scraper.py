from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
import json
from pathlib import Path
import re
from time import mktime

from bs4 import BeautifulSoup
import feedparser
import requests

FEED_NAME = "Sploitus.com Exploits RSS Feed"
FEED_URL = "https://sploitus.com/rss"
SOURCE_NAME = "Sploitus"
DEFAULT_CATEGORY = "Misc"
REPORT_PATH = Path("scraper/reports/sploitus_latest.json")

_IMAGE_SRC_REGEX = re.compile(r"<img[^>]+src=[\"']([^\"']+)[\"']", re.IGNORECASE)


@dataclass
class NormalizedFeedItem:
    source_name: str
    feed_url: str
    format: str
    title: str
    url: str
    author: str | None
    published_at: str
    tags: list[str]
    summary: str
    content: str
    image_url: str | None
    raw_category: list[str]
    scraped_at: str


def _extract_published_at(entry: dict) -> str:
    struct = entry.get("published_parsed") or entry.get("updated_parsed")
    if struct:
        return datetime.fromtimestamp(mktime(struct)).isoformat()
    return datetime.utcnow().isoformat()


def _fetch_page(url: str) -> tuple[str, str | None]:
    try:
        response = requests.get(url, timeout=12)
        response.raise_for_status()
        html = response.text
        soup = BeautifulSoup(html, "html.parser")

        og_image = soup.find("meta", attrs={"property": "og:image"})
        if not og_image:
            og_image = soup.find("meta", attrs={"name": "og:image"})
        image_url = (og_image.get("content") or "").strip() if og_image else None

        return html, image_url or None
    except Exception:
        return "", None


def _to_text(html: str, max_chars: int = 5000) -> str:
    return BeautifulSoup(html or "", "html.parser").get_text(" ", strip=True)[:max_chars]


def _extract_first_image(html: str) -> str | None:
    match = _IMAGE_SRC_REGEX.search(html or "")
    if match:
        return match.group(1).strip()
    return None


def scrape_sploitus(limit: int = 30) -> tuple[str, list[NormalizedFeedItem]]:
    parsed = feedparser.parse(FEED_URL)
    feed_format = parsed.version or "unknown"
    entries = getattr(parsed, "entries", [])[:limit]

    items: list[NormalizedFeedItem] = []
    now = datetime.utcnow().isoformat()

    for entry in entries:
        url = (entry.get("link") or "").strip()
        if not url:
            continue

        page_html, og_image = _fetch_page(url)
        page_text = _to_text(page_html, max_chars=5000)
        summary_text = page_text[:800] if page_text else ""
        image_url = og_image or _extract_first_image(page_html)

        item = NormalizedFeedItem(
            source_name=SOURCE_NAME,
            feed_url=FEED_URL,
            format=feed_format,
            title=(entry.get("title") or "Untitled").strip(),
            url=url,
            author=None,
            published_at=_extract_published_at(entry),
            tags=[],
            summary=summary_text,
            content=page_text,
            image_url=image_url,
            raw_category=[DEFAULT_CATEGORY],
            scraped_at=now,
        )
        items.append(item)

    return feed_format, items


def save_report(feed_format: str, items: list[NormalizedFeedItem]) -> Path:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "feed_name": FEED_NAME,
        "feed_url": FEED_URL,
        "format": feed_format,
        "fetched_at": datetime.utcnow().isoformat(),
        "count": len(items),
        "items": [asdict(item) for item in items],
    }
    REPORT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return REPORT_PATH


if __name__ == "__main__":
    detected_format, articles = scrape_sploitus(limit=20)
    out = save_report(detected_format, articles)
    print(f"Detected format: {detected_format} | Items: {len(articles)} | Output: {out.as_posix()}")
