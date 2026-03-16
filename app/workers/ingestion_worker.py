from datetime import datetime
import logging
import re

import feedparser
from sqlalchemy.orm import Session

from app.models.feed_run import FeedRun
from app.services.article_service import ArticleService

logger = logging.getLogger(__name__)

_IMAGE_SRC_REGEX = re.compile(r"<img[^>]+src=[\"']([^\"']+)[\"']", re.IGNORECASE)


def _extract_published_at(entry: dict) -> datetime:
    published_struct = entry.get("published_parsed") or entry.get("updated_parsed")
    if published_struct:
        return datetime(*published_struct[:6])
    return datetime.utcnow()


def _extract_category(entry: dict, fallback_category: str) -> str:
    tags = entry.get("tags") or []
    for tag in tags:
        term = (tag.get("term") or "").strip()
        if term:
            return term
    return fallback_category


def _extract_image_url(entry: dict) -> str | None:
    media_content = entry.get("media_content") or []
    for media in media_content:
        media_url = (media.get("url") or "").strip()
        if media_url:
            return media_url

    media_thumbnail = entry.get("media_thumbnail") or []
    for thumbnail in media_thumbnail:
        thumbnail_url = (thumbnail.get("url") or "").strip()
        if thumbnail_url:
            return thumbnail_url

    image_meta = entry.get("image") or {}
    image_url = (image_meta.get("href") or image_meta.get("url") or "").strip()
    if image_url:
        return image_url

    content_blocks = entry.get("content") or []
    for block in content_blocks:
        content_html = block.get("value") or ""
        match = _IMAGE_SRC_REGEX.search(content_html)
        if match:
            return match.group(1).strip()

    summary_html = entry.get("summary") or entry.get("description") or ""
    match = _IMAGE_SRC_REGEX.search(summary_html)
    if match:
        return match.group(1).strip()

    return None


def _infer_severity(title: str, description: str) -> str:
    text = f"{title} {description}".lower()
    if any(keyword in text for keyword in ["critical", "remote code execution", "rce", "zero-day", "privilege escalation", "root"]):
        return "Critical"
    if any(keyword in text for keyword in ["high", "vulnerability", "cve-"]):
        return "High"
    if any(keyword in text for keyword in ["medium", "patch", "advisory", "threat"]):
        return "Medium"
    if any(keyword in text for keyword in ["low", "hardening", "best practice"]):
        return "Low"
    return "Info"


def run_feed_ingestion(db: Session, feeds: list) -> dict:
    total_inserted = 0
    total_seen = 0

    for feed in feeds:
        run = FeedRun(feed_id=feed.id, status="running", started_at=datetime.utcnow())
        db.add(run)
        db.commit()
        db.refresh(run)

        inserted = 0
        deduped = 0
        fetched = 0

        try:
            parsed = feedparser.parse(feed.url)
            entries = getattr(parsed, "entries", [])
            fetched = len(entries)

            for entry in entries:
                total_seen += 1
                title = entry.get("title", "Untitled")
                description = entry.get("summary") or entry.get("description") or ""
                category = _extract_category(entry, feed.category)
                image_url = _extract_image_url(entry)
                published_at = _extract_published_at(entry)
                severity = _infer_severity(title, description)

                article = ArticleService.create_article(
                    db,
                    {
                        "feed_id": feed.id,
                        "title": title,
                        "description": description,
                        "summary": None,
                        "category": category,
                        "severity": severity,
                        "source_name": feed.name,
                        "source_url": entry.get("link", f"{feed.url}#{entry.get('id', total_seen)}"),
                        "image_url": image_url,
                        "published_at": published_at,
                    },
                )
                if article is None:
                    deduped += 1
                else:
                    inserted += 1

            run.status = "success"
            run.error_message = None
        except Exception as exc:
            run.status = "failed"
            run.error_message = str(exc)
            logger.exception("Ingestion failed for feed_id=%s", feed.id)

        run.fetched_count = fetched
        run.inserted_count = inserted
        run.deduplicated_count = deduped
        run.finished_at = datetime.utcnow()
        db.commit()

        total_inserted += inserted

    return {"inserted": total_inserted, "seen": total_seen}
