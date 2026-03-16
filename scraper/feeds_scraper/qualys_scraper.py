from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
import json
from pathlib import Path
import re
from time import mktime

from bs4 import BeautifulSoup
import feedparser

FEED_NAME = "Vulnerabilities and Threat Research – Qualys Security Blog"
FEED_URL = "https://blog.qualys.com/feed"
SOURCE_NAME = "Qualys Security Blog"
DEFAULT_CATEGORY = "Crypto"
REPORT_PATH = Path("scraper/reports/qualys_latest.json")

_IMAGE_SRC_REGEX = re.compile(r"<img[^>]+src=[\"']([^\"']+)[\"']", re.IGNORECASE)


@dataclass
class QualysArticle:
    title: str
    source_url: str
    published_at: str
    category: str
    source_name: str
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


def _extract_description(entry: dict, max_chars: int = 1200) -> str:
    content_blocks = entry.get("content") or []
    html = content_blocks[0].get("value") if content_blocks else (entry.get("summary") or entry.get("description") or "")
    text = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)
    return text[:max_chars]


def _extract_category(entry: dict) -> str:
    tags = entry.get("tags") or []
    for tag in tags:
        term = (tag.get("term") or "").strip()
        if term:
            return term
    return DEFAULT_CATEGORY


def _extract_published_at(entry: dict) -> str:
    struct = entry.get("published_parsed") or entry.get("updated_parsed")
    if struct:
        return datetime.fromtimestamp(mktime(struct)).isoformat()
    return datetime.utcnow().isoformat()


def scrape_qualys(limit: int = 30) -> list[QualysArticle]:
    parsed = feedparser.parse(FEED_URL)
    entries = getattr(parsed, "entries", [])[:limit]

    items: list[QualysArticle] = []
    for entry in entries:
        article = QualysArticle(
            title=(entry.get("title") or "Untitled").strip(),
            source_url=(entry.get("link") or "").strip(),
            published_at=_extract_published_at(entry),
            category=_extract_category(entry),
            source_name=SOURCE_NAME,
            description=_extract_description(entry),
            image_url=_extract_image_url(entry),
        )

        if not article.source_url:
            continue

        items.append(article)

    return items


def save_report(items: list[QualysArticle]) -> Path:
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
    articles = scrape_qualys(limit=20)
    out = save_report(articles)

    print("=" * 80)
    print("Qualys Feed Scraper")
    print("=" * 80)
    print(f"Feed URL     : {FEED_URL}")
    print(f"Items fetched: {len(articles)}")
    print(f"Output file  : {out.as_posix()}")
    if articles:
        print(f"First title  : {articles[0].title}")
        print(f"First image  : {articles[0].image_url}")
    print("=" * 80)
