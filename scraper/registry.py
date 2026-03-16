from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
import json
from pathlib import Path
import re

SCRAPER_DIR = Path(__file__).resolve().parent
FEEDS_SCRAPER_DIR = SCRAPER_DIR / "feeds_scraper"
REPORT_DIR = SCRAPER_DIR / "reports"
STATE_FILE = SCRAPER_DIR / "runtime_state.json"
DEFAULT_INTERVAL_MINUTES = 45
MAX_BACKOFF_MINUTES = 360

DISABLED_SCRAPERS = {
    "corelan_scraper": "known failing feed",
    "intigriti_scraper": "known failing feed",
    "sonar_blog_scraper": "known failing feed",
    "spiderlabs_trustwave_scraper": "known failing feed",
    "starlabs_publications_scraper": "known failing feed",
}


@dataclass
class ScraperSpec:
    name: str
    script_path: Path
    report_path: Path
    feed_name: str | None
    feed_url: str | None
    source_name: str | None
    category: str | None
    disabled_reason: str | None = None


def _extract_value(pattern: str, text: str) -> str | None:
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        return None
    return match.group(1).strip()


def inspect_script_metadata(script_path: Path) -> ScraperSpec:
    text = script_path.read_text(encoding="utf-8")
    stem = script_path.stem
    base_name = stem.replace("_scraper", "")

    report_value = _extract_value(r'report_path\s*=\s*["\']([^"\']+)["\']', text)
    if not report_value:
        report_value = _extract_value(r'REPORT_PATH\s*=\s*Path\(["\']([^"\']+)["\']\)', text)
    if report_value:
        report_candidate = Path(report_value)
        report_parts = report_candidate.parts
        if report_parts and report_parts[0].lower() == "scraper":
            report_candidate = Path(*report_parts[1:])
        report_path = (SCRAPER_DIR / report_candidate).resolve()
    else:
        report_path = REPORT_DIR / f"{base_name}_latest.json"

    feed_name = _extract_value(r'feed_name\s*=\s*["\']([^"\']+)["\']', text) or _extract_value(r'FEED_NAME\s*=\s*["\']([^"\']+)["\']', text)
    feed_url = _extract_value(r'feed_url\s*=\s*["\']([^"\']+)["\']', text) or _extract_value(r'FEED_URL\s*=\s*["\']([^"\']+)["\']', text)
    source_name = _extract_value(r'source_name\s*=\s*["\']([^"\']+)["\']', text) or _extract_value(r'SOURCE_NAME\s*=\s*["\']([^"\']+)["\']', text)
    category = _extract_value(r'default_category\s*=\s*["\']([^"\']+)["\']', text) or _extract_value(r'DEFAULT_CATEGORY\s*=\s*["\']([^"\']+)["\']', text)

    return ScraperSpec(
        name=stem,
        script_path=script_path,
        report_path=report_path,
        feed_name=feed_name,
        feed_url=feed_url,
        source_name=source_name,
        category=category,
        disabled_reason=DISABLED_SCRAPERS.get(stem),
    )


def discover_scrapers(include_disabled: bool = False) -> list[ScraperSpec]:
    specs: list[ScraperSpec] = []
    for script_path in sorted(FEEDS_SCRAPER_DIR.glob("*_scraper.py")):
        if script_path.name == "_generic_feed_scraper.py":
            continue
        spec = inspect_script_metadata(script_path)
        if not include_disabled and spec.disabled_reason:
            continue
        specs.append(spec)
    return specs


def load_state() -> dict:
    if not STATE_FILE.exists():
        return {"scrapers": {}}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"scrapers": {}}


def save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def get_scraper_state(state: dict, scraper_name: str) -> dict:
    scrapers = state.setdefault("scrapers", {})
    return scrapers.setdefault(
        scraper_name,
        {
            "last_run_at": None,
            "last_success_at": None,
            "last_error": None,
            "consecutive_failures": 0,
            "next_eligible_at": None,
        },
    )


def is_scraper_eligible(scraper_state: dict, now: datetime | None = None) -> bool:
    now = now or datetime.utcnow()
    next_eligible_at = scraper_state.get("next_eligible_at")
    if not next_eligible_at:
        return True
    try:
        return datetime.fromisoformat(next_eligible_at) <= now
    except ValueError:
        return True


def schedule_next_retry(scraper_state: dict, now: datetime | None = None) -> str:
    now = now or datetime.utcnow()
    failures = max(1, int(scraper_state.get("consecutive_failures", 0)))
    delay_minutes = min(DEFAULT_INTERVAL_MINUTES * (2 ** (failures - 1)), MAX_BACKOFF_MINUTES)
    next_eligible = now + timedelta(minutes=delay_minutes)
    scraper_state["next_eligible_at"] = next_eligible.isoformat()
    return scraper_state["next_eligible_at"]