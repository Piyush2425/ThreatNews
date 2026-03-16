from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
import json
from pathlib import Path
import re
from time import mktime
from types import SimpleNamespace
from typing import Any

from bs4 import BeautifulSoup
import feedparser
import requests

_IMAGE_SRC_REGEX = re.compile(r"<img[^>]+src=[\"']([^\"']+)[\"']", re.IGNORECASE)
SCRAPER_ROOT = Path(__file__).resolve().parent.parent


@dataclass
class FeedConfig:
    feed_name: str
    feed_url: str
    source_name: str
    default_category: str
    report_path: str
    fallback_urls: list[str] | None = None
    fetch_page_if_sparse: bool = False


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


def _to_text(value: str, max_chars: int) -> str:
    raw = value or ""
    if "<" not in raw and ">" not in raw:
        return raw.strip()[:max_chars]
    return BeautifulSoup(raw, "html.parser").get_text(" ", strip=True)[:max_chars]


def _extract_tags(entry: dict[str, Any]) -> list[str]:
    tags = entry.get("tags") or []
    values = [(tag.get("term") or "").strip() for tag in tags]
    return [value for value in values if value]


def _extract_author(entry: dict[str, Any]) -> str | None:
    author = (entry.get("author") or "").strip()
    if author:
        return author
    detail = entry.get("author_detail") or {}
    name = (detail.get("name") or "").strip()
    return name or None


def _extract_published(entry: dict[str, Any]) -> str:
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if parsed:
        return datetime.fromtimestamp(mktime(parsed)).isoformat()
    return datetime.utcnow().isoformat()


def _extract_image(entry: dict[str, Any], html: str) -> str | None:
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

    gd_image = entry.get("gd_image") or {}
    gd_url = (gd_image.get("src") or gd_image.get("url") or "").strip()
    if gd_url:
        return gd_url

    match = _IMAGE_SRC_REGEX.search(html or "")
    if match:
        return match.group(1).strip()

    return None


def _fetch_page(url: str) -> tuple[str, str | None]:
    try:
        response = requests.get(url, timeout=12)
        response.raise_for_status()
        html = response.text
        soup = BeautifulSoup(html, "html.parser")
        meta = soup.find("meta", attrs={"property": "og:image"}) or soup.find("meta", attrs={"name": "og:image"})
        og_image = (meta.get("content") or "").strip() if meta else None
        return html, og_image or None
    except Exception:
        return "", None


def _parse_first_working_feed(urls: list[str]) -> tuple[str, Any]:
    selected = urls[0]
    parsed: Any = SimpleNamespace(version="unknown", entries=[], bozo=True)

    for candidate in urls:
        try:
            current = feedparser.parse(candidate)
        except Exception:
            current = SimpleNamespace(version="unknown", entries=[], bozo=True)

        selected = candidate
        parsed = current
        if len(getattr(parsed, "entries", [])) > 0:
            break

    return selected, parsed


def scrape_with_config(config: FeedConfig, limit: int = 30) -> tuple[str, str, list[NormalizedFeedItem]]:
    urls = [config.feed_url] + (config.fallback_urls or [])
    used_url, parsed = _parse_first_working_feed(urls)
    feed_format = parsed.version or "unknown"
    entries = getattr(parsed, "entries", [])[:limit]

    items: list[NormalizedFeedItem] = []
    now = datetime.utcnow().isoformat()

    for entry in entries:
        link = (entry.get("link") or entry.get("href") or "").strip()
        if not link:
            continue

        content_blocks = entry.get("content") or []
        raw_html = content_blocks[0].get("value") if content_blocks else (entry.get("summary") or entry.get("description") or "")

        page_html = ""
        page_image = None
        if config.fetch_page_if_sparse and (not raw_html or len(_to_text(raw_html, 300)) < 30):
            page_html, page_image = _fetch_page(link)

        body_html = raw_html or page_html
        tags = _extract_tags(entry)

        item = NormalizedFeedItem(
            source_name=config.source_name,
            feed_url=used_url,
            format=feed_format,
            title=(entry.get("title") or "Untitled").strip(),
            url=link,
            author=_extract_author(entry),
            published_at=_extract_published(entry),
            tags=tags,
            summary=_to_text(entry.get("summary") or entry.get("description") or page_html, 800),
            content=_to_text(body_html, 5000),
            image_url=page_image or _extract_image(entry, body_html),
            raw_category=tags if tags else [config.default_category],
            scraped_at=now,
        )
        items.append(item)

    return used_url, feed_format, items


def save_report(config: FeedConfig, used_url: str, feed_format: str, items: list[NormalizedFeedItem]) -> Path:
    report_path = Path(config.report_path)
    if not report_path.is_absolute():
        report_parts = report_path.parts
        if report_parts and report_parts[0].lower() == "scraper":
            report_path = SCRAPER_ROOT.joinpath(*report_parts[1:])
        else:
            report_path = SCRAPER_ROOT / report_path
    report_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "feed_name": config.feed_name,
        "feed_url": config.feed_url,
        "resolved_feed_url": used_url,
        "format": feed_format,
        "fetched_at": datetime.utcnow().isoformat(),
        "count": len(items),
        "items": [asdict(item) for item in items],
    }
    report_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return report_path


def run_scraper(config: FeedConfig, limit: int = 30) -> tuple[str, int, Path]:
    used_url, detected_format, items = scrape_with_config(config=config, limit=limit)
    out = save_report(config=config, used_url=used_url, feed_format=detected_format, items=items)
    print(f"Detected format: {detected_format} | Items: {len(items)} | Feed used: {used_url} | Output: {out.as_posix()}")
    return detected_format, len(items), out
