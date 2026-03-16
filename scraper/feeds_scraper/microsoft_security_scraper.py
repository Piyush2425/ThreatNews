from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
import json
from pathlib import Path
import re
from time import mktime

from bs4 import BeautifulSoup
import feedparser

FEED_NAME = "Microsoft Security Blog"
FEED_URL = "https://www.microsoft.com/security/blog/feed/"
SOURCE_NAME = "Microsoft Security Blog"
DEFAULT_CATEGORY = "Misc"
REPORT_PATH = Path("scraper/reports/microsoft_security_latest.json")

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


def _extract_image_url(entry: dict) -> str | None:
    media_content = entry.get("media_content") or []
    for media in media_content:
        media_url = (media.get("url") or "").strip()
        if media_url:
            return media_url

    media_thumbnail = entry.get("media_thumbnail") or []
    for thumb in media_thumbnail:
        thumb_url = (thumb.get("url") or "").strip()
        if thumb_url:
            return thumb_url

    content_blocks = entry.get("content") or []
    for block in content_blocks:
        html = block.get("value") or ""
        match = _IMAGE_SRC_REGEX.search(html)
        if match:
            return match.group(1).strip()

    summary_html = entry.get("summary") or entry.get("description") or ""
    match = _IMAGE_SRC_REGEX.search(summary_html)
    if match:
        return match.group(1).strip()

    return None


def _to_text(html: str, max_chars: int = 5000) -> str:
    text = BeautifulSoup(html or "", "html.parser").get_text(" ", strip=True)
    return text[:max_chars]


def _extract_tags(entry: dict) -> list[str]:
    tags = entry.get("tags") or []
    values = [(tag.get("term") or "").strip() for tag in tags]
    return [value for value in values if value]


def _extract_author(entry: dict) -> str | None:
    author = (entry.get("author") or "").strip()
    if author:
        return author
    author_detail = entry.get("author_detail") or {}
    name = (author_detail.get("name") or "").strip()
    return name or None


def _extract_published_at(entry: dict) -> str:
    struct = entry.get("published_parsed") or entry.get("updated_parsed")
    if struct:
        return datetime.fromtimestamp(mktime(struct)).isoformat()
    return datetime.utcnow().isoformat()


def scrape_microsoft_security(limit: int = 30) -> tuple[str, list[NormalizedFeedItem]]:
    parsed = feedparser.parse(FEED_URL)
    feed_format = parsed.version or "unknown"
    entries = getattr(parsed, "entries", [])[:limit]

    items: list[NormalizedFeedItem] = []
    now = datetime.utcnow().isoformat()

    for entry in entries:
        content_blocks = entry.get("content") or []
        raw_html = content_blocks[0].get("value") if content_blocks else (entry.get("summary") or entry.get("description") or "")
        summary = _to_text(entry.get("summary") or entry.get("description") or "", max_chars=800)
        tags = _extract_tags(entry)

        item = NormalizedFeedItem(
            source_name=SOURCE_NAME,
            feed_url=FEED_URL,
            format=feed_format,
            title=(entry.get("title") or "Untitled").strip(),
            url=(entry.get("link") or "").strip(),
            author=_extract_author(entry),
            published_at=_extract_published_at(entry),
            tags=tags,
            summary=summary,
            content=_to_text(raw_html, max_chars=5000),
            image_url=_extract_image_url(entry),
            raw_category=tags if tags else [DEFAULT_CATEGORY],
            scraped_at=now,
        )

        if not item.url:
            continue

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
    detected_format, articles = scrape_microsoft_security(limit=20)
    out = save_report(detected_format, articles)

    print("=" * 80)
    print("Microsoft Security Feed Scraper")
    print("=" * 80)
    print(f"Feed URL       : {FEED_URL}")
    print(f"Detected format: {detected_format}")
    print(f"Items fetched  : {len(articles)}")
    print(f"Output file    : {out.as_posix()}")
    if articles:
        print(f"First title    : {articles[0].title}")
        print(f"First image    : {articles[0].image_url}")
    print("=" * 80)
