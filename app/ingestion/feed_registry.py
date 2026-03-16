import csv
from pathlib import Path

from sqlalchemy.orm import Session

from app.services.feed_service import FeedService


def _pick(row: dict, keys: list[str]) -> str:
    for key in keys:
        value = row.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return ""


def bootstrap_feeds_from_csv(db: Session, csv_path: str | None = None) -> int:
    if csv_path:
        csv_files = [Path(csv_path)]
    else:
        feeds_dir = Path("scraper") / "feeds"
        csv_files = sorted(feeds_dir.glob("*.csv")) if feeds_dir.exists() else []
        if not csv_files:
            legacy_app_csv_dir = Path("app") / "feeds"
            csv_files = sorted(legacy_app_csv_dir.glob("*.csv")) if legacy_app_csv_dir.exists() else []
        if not csv_files:
            legacy_csv = Path("CyberSecurity_Threat_Feeds.csv")
            if legacy_csv.exists():
                csv_files = [legacy_csv]

    created_or_existing = 0
    for file_path in csv_files:
        if not file_path.exists():
            continue

        with file_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                url = _pick(row, ["RSS/XML URL", "rss_url", "link", "url"])
                if not url:
                    continue

                name = _pick(row, ["Feed Name", "name", "source", "title"]) or url
                category = _pick(row, ["Category", "category"]) or "general"
                source_metadata = _pick(row, ["Website URL", "website", "metadata"]) or None
                schedule = _pick(row, ["Schedule", "schedule"]) or None

                FeedService.create_feed(
                    db,
                    {
                        "name": name,
                        "url": url,
                        "category": category,
                        "source_type": "rss",
                        "source_metadata": source_metadata,
                        "is_active": True,
                        "schedule_cron": schedule,
                    },
                )
                created_or_existing += 1

    return created_or_existing
