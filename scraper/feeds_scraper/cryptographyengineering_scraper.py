from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
import json
from pathlib import Path
import re
from time import mktime

from bs4 import BeautifulSoup
import feedparser

FEED_NAME = "A Few Thoughts on Cryptographic Engineering"
FEED_URL = "http://blog.cryptographyengineering.com/feeds/posts/default"
SOURCE_NAME = "Cryptography Engineering"
DEFAULT_CATEGORY = "Crypto"
REPORT_PATH = Path("scraper/reports/cryptographyengineering_latest.json")

_IMAGE_SRC_REGEX = re.compile(r"<img[^>]+src=[\"']([^\"']+)[\"']", re.IGNORECASE)


@dataclass
class CryptoEngineeringArticle:
    title: str
    source_url: str
    author: str | None
    published_at: str
    categories: list[str]
    category: str
    source_name: str
    summary: str
    description: str
    image_url: str | None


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


def _extract_text(entry: dict, max_chars: int = 1400) -> str:
    content_blocks = entry.get("content") or []
    html = content_blocks[0].get("value") if content_blocks else (entry.get("summary") or entry.get("description") or "")
    text = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)
    return text[:max_chars]


def _extract_categories(entry: dict) -> list[str]:
    tags = entry.get("tags") or []
    values = [(tag.get("term") or "").strip() for tag in tags]
    return [value for value in values if value]


def _extract_category(entry: dict) -> str:
    categories = _extract_categories(entry)
    return categories[0] if categories else DEFAULT_CATEGORY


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


def scrape_cryptographyengineering(limit: int = 30) -> list[CryptoEngineeringArticle]:
    parsed = feedparser.parse(FEED_URL)
    entries = getattr(parsed, "entries", [])[:limit]

    items: list[CryptoEngineeringArticle] = []
    for entry in entries:
        article = CryptoEngineeringArticle(
            title=(entry.get("title") or "Untitled").strip(),
            source_url=(entry.get("link") or "").strip(),
            author=_extract_author(entry),
            published_at=_extract_published_at(entry),
            categories=_extract_categories(entry),
            category=_extract_category(entry),
            source_name=SOURCE_NAME,
            summary=(entry.get("summary") or "").strip(),
            description=_extract_text(entry),
            image_url=_extract_image_url(entry),
        )

        if not article.source_url:
            continue

        items.append(article)

    return items


def save_report(items: list[CryptoEngineeringArticle]) -> Path:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "feed_name": FEED_NAME,
        "feed_url": FEED_URL,
        "fetched_at": datetime.utcnow().isoformat(),
        "count": len(items),
        "items": [asdict(item) for item in items],
    }
    REPORT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return REPORT_PATH


if __name__ == "__main__":
    articles = scrape_cryptographyengineering(limit=20)
    out = save_report(articles)

    print("=" * 80)
    print("Cryptography Engineering Feed Scraper")
    print("=" * 80)
    print(f"Feed URL     : {FEED_URL}")
    print(f"Items fetched: {len(articles)}")
    print(f"Output file  : {out.as_posix()}")
    if articles:
        print(f"First title  : {articles[0].title}")
        print(f"First image  : {articles[0].image_url}")
    print("=" * 80)
