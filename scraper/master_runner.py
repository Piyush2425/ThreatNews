from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
from typing import Any

from bs4 import BeautifulSoup
import requests
from sqlalchemy.orm import Session

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.models.article import Article
from app.models.feed import Feed
from app.models.feed_run import FeedRun
from app.services.article_service import ArticleService
from app.workers.ingestion_worker import _infer_severity
from scraper.registry import discover_scrapers, get_scraper_state, is_scraper_eligible, load_state, save_state, schedule_next_retry

REQUEST_TIMEOUT_SECONDS = 15


def _parse_datetime(value: str | None) -> datetime:
    if not value:
        return datetime.utcnow()
    candidate = value.strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(candidate)
        return parsed.replace(tzinfo=None) if parsed.tzinfo else parsed
    except ValueError:
        return datetime.utcnow()


def _to_text(value: str | None, max_chars: int) -> str:
    if not value:
        return ""
    if "<" not in value and ">" not in value:
        return value.strip()[:max_chars]
    return BeautifulSoup(value, "html.parser").get_text(" ", strip=True)[:max_chars]


def _extract_og_image(html: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    meta = soup.find("meta", attrs={"property": "og:image"}) or soup.find("meta", attrs={"name": "og:image"})
    if not meta:
        return None
    content = (meta.get("content") or "").strip()
    return content or None


def _extract_main_text(html: str, max_chars: int = 5000) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    article = soup.find("article")
    if article:
        return article.get_text(" ", strip=True)[:max_chars]
    main = soup.find("main")
    if main:
        return main.get_text(" ", strip=True)[:max_chars]
    body = soup.body
    return body.get_text(" ", strip=True)[:max_chars] if body else ""


def _enrich_article(url: str, current_summary: str, current_content: str, current_image_url: str | None) -> dict[str, Any]:
    needs_content = len((current_content or "").strip()) < 120
    needs_image = not (current_image_url or "").strip()
    if not needs_content and not needs_image:
        return {"summary": current_summary, "content": current_content, "image_url": current_image_url}

    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
    except Exception:
        return {"summary": current_summary, "content": current_content, "image_url": current_image_url}

    html = response.text
    enriched_content = current_content
    enriched_summary = current_summary
    enriched_image_url = current_image_url

    if needs_content:
        extracted_text = _extract_main_text(html)
        if extracted_text:
            enriched_content = extracted_text
            if len((current_summary or "").strip()) < 60:
                enriched_summary = extracted_text[:800]

    if needs_image:
        enriched_image_url = _extract_og_image(html)

    return {
        "summary": enriched_summary,
        "content": enriched_content,
        "image_url": enriched_image_url,
    }


def _load_report(report_path: Path) -> dict[str, Any]:
    return json.loads(report_path.read_text(encoding="utf-8"))


def _normalize_item(item: dict[str, Any], report: dict[str, Any], fallback_category: str | None, fallback_source_name: str | None) -> dict[str, Any] | None:
    source_url = (item.get("url") or item.get("source_url") or "").strip()
    if not source_url:
        return None

    raw_category = item.get("raw_category") or item.get("category") or fallback_category or "Misc"
    if isinstance(raw_category, list):
        category = next((value for value in raw_category if value), fallback_category or "Misc")
    else:
        category = str(raw_category).strip() or fallback_category or "Misc"

    description = _to_text(item.get("description") or item.get("summary") or item.get("content") or "", 2000)
    summary = _to_text(item.get("summary") or item.get("description") or item.get("content") or "", 1000)
    content = _to_text(item.get("content") or item.get("description") or item.get("summary") or "", 5000)
    enriched = _enrich_article(source_url, summary, content, item.get("image_url"))

    return {
        "title": (item.get("title") or "Untitled").strip(),
        "description": description or enriched["summary"],
        "summary": enriched["summary"] or summary,
        "content": enriched["content"] or content,
        "category": category,
        "severity": _infer_severity(item.get("title") or "", description or summary),
        "source_name": (item.get("source_name") or fallback_source_name or report.get("feed_name") or "Unknown Source").strip(),
        "source_url": source_url,
        "image_url": enriched["image_url"],
        "published_at": _parse_datetime(item.get("published_at") or report.get("fetched_at")),
    }


def _ensure_feed(db: Session, report: dict[str, Any], spec) -> Feed:
    feed_url = report.get("resolved_feed_url") or report.get("feed_url") or spec.feed_url or spec.report_path.as_posix()
    existing = db.query(Feed).filter(Feed.url == feed_url).first()
    if existing:
        if spec.category and not existing.category:
            existing.category = spec.category
        if spec.source_name and not existing.name:
            existing.name = spec.source_name
        db.commit()
        db.refresh(existing)
        return existing

    feed = Feed(
        name=(report.get("feed_name") or spec.source_name or spec.feed_name or spec.name).strip(),
        url=feed_url,
        category=(spec.category or "Misc").strip(),
        source_type="rss",
        is_active=True,
        healthy=True,
    )
    db.add(feed)
    db.commit()
    db.refresh(feed)
    return feed


def _upsert_article(db: Session, feed_id: int, payload: dict[str, Any]) -> str:
    dedupe_hash = Article.build_dedupe_hash(payload["title"], payload["source_url"], payload["published_at"])
    existing = db.query(Article).filter(
        (Article.source_url == payload["source_url"]) | (Article.dedupe_hash == dedupe_hash)
    ).first()
    if existing:
        changed = False
        if not (existing.image_url or "").strip() and payload.get("image_url"):
            existing.image_url = payload["image_url"]
            changed = True
        if len((existing.summary or "").strip()) < 60 and payload.get("summary"):
            existing.summary = payload["summary"]
            changed = True
        if len((existing.description or "").strip()) < 60 and payload.get("description"):
            existing.description = payload["description"]
            changed = True
        if changed:
            db.commit()
            db.refresh(existing)
            return "updated"
        return "deduped"

    created = ArticleService.create_article(
        db,
        {
            "feed_id": feed_id,
            "title": payload["title"],
            "description": payload["description"],
            "summary": payload["summary"],
            "category": payload["category"],
            "severity": payload["severity"],
            "source_name": payload["source_name"],
            "source_url": payload["source_url"],
            "image_url": payload["image_url"],
            "published_at": payload["published_at"],
        },
    )
    return "inserted" if created else "deduped"


def _run_script(spec) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, spec.script_path.name],
        cwd=spec.script_path.parent,
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
    )


def run_master(limit: int | None = None, include_disabled: bool = False, force: bool = False) -> dict[str, Any]:
    init_db(seed_feeds=True)
    state = load_state()
    specs = discover_scrapers(include_disabled=include_disabled)
    if limit is not None:
        specs = specs[:limit]

    results: list[dict[str, Any]] = []
    now = datetime.utcnow()

    with SessionLocal() as db:
        for spec in specs:
            print(f"[RUN] {spec.name}", flush=True)
            scraper_state = get_scraper_state(state, spec.name)
            if spec.disabled_reason and not include_disabled:
                print(f"[SKIP] {spec.name} disabled: {spec.disabled_reason}", flush=True)
                continue
            if not force and not is_scraper_eligible(scraper_state, now=now):
                print(f"[SKIP] {spec.name} backoff active", flush=True)
                results.append({"scraper": spec.name, "status": "skipped", "reason": "backoff"})
                continue

            started_at = datetime.utcnow()
            scraper_state["last_run_at"] = started_at.isoformat()
            process = _run_script(spec)

            run: FeedRun | None = None
            inserted = 0
            deduped = 0
            updated = 0
            fetched = 0

            try:
                if process.returncode != 0:
                    raise RuntimeError((process.stderr or process.stdout or "scraper failed").strip())

                if not spec.report_path.exists():
                    raise FileNotFoundError(f"Missing report file: {spec.report_path}")

                report = _load_report(spec.report_path)
                feed = _ensure_feed(db, report, spec)
                run = FeedRun(feed_id=feed.id, status="running", started_at=started_at)
                db.add(run)
                db.commit()
                db.refresh(run)

                items = report.get("items") or []
                fetched = len(items)
                for item in items:
                    normalized = _normalize_item(item, report, spec.category, spec.source_name)
                    if not normalized:
                        continue
                    outcome = _upsert_article(db, feed.id, normalized)
                    if outcome == "inserted":
                        inserted += 1
                    elif outcome == "updated":
                        updated += 1
                    else:
                        deduped += 1

                feed.last_checked_at = datetime.utcnow()
                feed.healthy = True
                feed.retry_count = 0
                run.status = "success"
                run.error_message = None
                scraper_state["last_success_at"] = datetime.utcnow().isoformat()
                scraper_state["last_error"] = None
                scraper_state["consecutive_failures"] = 0
                scraper_state["next_eligible_at"] = None
            except Exception as exc:
                error_message = str(exc)
                scraper_state["last_error"] = error_message
                scraper_state["consecutive_failures"] = int(scraper_state.get("consecutive_failures", 0)) + 1
                schedule_next_retry(scraper_state)

                if run is None and spec.feed_url:
                    existing_feed = db.query(Feed).filter(Feed.url == spec.feed_url).first()
                    if existing_feed:
                        run = FeedRun(feed_id=existing_feed.id, status="failed", started_at=started_at)
                        db.add(run)
                        db.commit()
                        db.refresh(run)

                if run is not None:
                    run.status = "failed"
                    run.error_message = error_message

                if spec.feed_url:
                    existing_feed = db.query(Feed).filter(Feed.url == spec.feed_url).first()
                    if existing_feed:
                        existing_feed.last_checked_at = datetime.utcnow()
                        existing_feed.healthy = False
                        existing_feed.retry_count = int(existing_feed.retry_count or 0) + 1
                        existing_feed.failure_count = int(existing_feed.failure_count or 0) + 1

                db.commit()
                results.append({"scraper": spec.name, "status": "failed", "error": error_message})
                print(f"[FAIL] {spec.name}: {error_message}", flush=True)
            else:
                if run is not None:
                    run.fetched_count = fetched
                    run.inserted_count = inserted
                    run.deduplicated_count = deduped + updated
                    run.finished_at = datetime.utcnow()
                db.commit()
                results.append(
                    {
                        "scraper": spec.name,
                        "status": "success",
                        "fetched": fetched,
                        "inserted": inserted,
                        "deduped": deduped,
                        "updated": updated,
                    }
                )
                print(
                    f"[OK] {spec.name} fetched={fetched} inserted={inserted} deduped={deduped} updated={updated}",
                    flush=True,
                )
            finally:
                if run is not None and run.finished_at is None:
                    run.finished_at = datetime.utcnow()
                    db.commit()

    save_state(state)
    summary = {
        "started_at": now.isoformat(),
        "total": len(results),
        "success": sum(1 for item in results if item["status"] == "success"),
        "failed": sum(1 for item in results if item["status"] == "failed"),
        "skipped": sum(1 for item in results if item["status"] == "skipped"),
        "results": results,
    }
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run feed scrapers and ingest results")
    parser.add_argument("--limit", type=int, default=None, help="Run only first N discovered scrapers")
    parser.add_argument("--include-disabled", action="store_true", help="Include disabled scrapers")
    parser.add_argument("--force", action="store_true", help="Ignore backoff eligibility checks")
    args = parser.parse_args()
    run_master(limit=args.limit, include_disabled=args.include_disabled, force=args.force)