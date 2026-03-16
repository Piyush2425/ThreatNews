from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app.models.feed import Feed
from app.models.feed_run import FeedRun
from scraper.registry import discover_scrapers, load_state


class ScraperStatusService:
    @staticmethod
    def _to_iso(value: datetime | None) -> str | None:
        if value is None:
            return None
        return value.isoformat()

    @staticmethod
    def _derive_runtime_status(disabled_reason: str | None, next_eligible_at: str | None, last_error: str | None) -> str:
        if disabled_reason:
            return "disabled"
        if next_eligible_at:
            try:
                if datetime.fromisoformat(next_eligible_at) > datetime.utcnow():
                    return "backoff"
            except ValueError:
                pass
        if last_error:
            return "error"
        return "ready"

    @staticmethod
    def get_scraper_status(db: Session) -> dict[str, Any]:
        runtime_state = load_state()
        runtime_scrapers = runtime_state.get("scrapers", {})
        scraper_specs = discover_scrapers(include_disabled=True)

        feeds = db.query(Feed).all()
        feed_by_url = {feed.url: feed for feed in feeds}

        latest_run_subquery = (
            db.query(FeedRun.feed_id, func.max(FeedRun.id).label("max_id"))
            .group_by(FeedRun.feed_id)
            .subquery()
        )
        latest_runs = (
            db.query(FeedRun)
            .join(latest_run_subquery, FeedRun.id == latest_run_subquery.c.max_id)
            .all()
        )
        latest_run_by_feed = {run.feed_id: run for run in latest_runs}

        scraper_items: list[dict[str, Any]] = []
        for spec in scraper_specs:
            runtime = runtime_scrapers.get(spec.name, {})
            feed = feed_by_url.get(spec.feed_url or "")
            latest_run = latest_run_by_feed.get(feed.id) if feed else None

            last_error = runtime.get("last_error")
            next_eligible_at = runtime.get("next_eligible_at")

            scraper_items.append(
                {
                    "scraper": spec.name,
                    "source_name": spec.source_name,
                    "feed_name": spec.feed_name,
                    "feed_url": spec.feed_url,
                    "category": spec.category,
                    "script_path": str(spec.script_path),
                    "report_path": str(Path(spec.report_path)),
                    "disabled_reason": spec.disabled_reason,
                    "runtime_status": ScraperStatusService._derive_runtime_status(spec.disabled_reason, next_eligible_at, last_error),
                    "state": {
                        "last_run_at": runtime.get("last_run_at"),
                        "last_success_at": runtime.get("last_success_at"),
                        "last_error": last_error,
                        "consecutive_failures": int(runtime.get("consecutive_failures", 0) or 0),
                        "next_eligible_at": next_eligible_at,
                    },
                    "db_feed": (
                        {
                            "id": feed.id,
                            "name": feed.name,
                            "healthy": feed.healthy,
                            "retry_count": int(feed.retry_count or 0),
                            "failure_count": int(feed.failure_count or 0),
                            "last_checked_at": ScraperStatusService._to_iso(feed.last_checked_at),
                        }
                        if feed
                        else None
                    ),
                    "last_run": (
                        {
                            "status": latest_run.status,
                            "fetched_count": int(latest_run.fetched_count or 0),
                            "inserted_count": int(latest_run.inserted_count or 0),
                            "deduplicated_count": int(latest_run.deduplicated_count or 0),
                            "error_message": latest_run.error_message,
                            "started_at": ScraperStatusService._to_iso(latest_run.started_at),
                            "finished_at": ScraperStatusService._to_iso(latest_run.finished_at),
                        }
                        if latest_run
                        else None
                    ),
                }
            )

        recent_failures_query = (
            db.query(FeedRun, Feed)
            .join(Feed, Feed.id == FeedRun.feed_id)
            .filter(FeedRun.status == "failed")
            .order_by(desc(FeedRun.started_at))
            .limit(10)
            .all()
        )
        recent_failures = [
            {
                "feed_id": feed.id,
                "feed_name": feed.name,
                "feed_url": feed.url,
                "status": run.status,
                "error_message": run.error_message,
                "started_at": ScraperStatusService._to_iso(run.started_at),
                "finished_at": ScraperStatusService._to_iso(run.finished_at),
            }
            for run, feed in recent_failures_query
        ]

        totals = {
            "configured_scrapers": len(scraper_specs),
            "disabled_scrapers": sum(1 for item in scraper_items if item["disabled_reason"]),
            "backoff_scrapers": sum(1 for item in scraper_items if item["runtime_status"] == "backoff"),
            "error_scrapers": sum(1 for item in scraper_items if item["runtime_status"] == "error"),
            "active_feeds": sum(1 for feed in feeds if feed.is_active),
            "unhealthy_feeds": sum(1 for feed in feeds if not feed.healthy),
        }

        return {
            "generated_at": datetime.utcnow().isoformat(),
            "totals": totals,
            "recent_failures": recent_failures,
            "scrapers": scraper_items,
        }
