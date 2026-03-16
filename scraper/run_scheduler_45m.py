from __future__ import annotations

from datetime import datetime
import time

from master_runner import run_master
from registry import DEFAULT_INTERVAL_MINUTES


def main() -> None:
    interval_seconds = DEFAULT_INTERVAL_MINUTES * 60
    while True:
        started_at = datetime.utcnow().isoformat()
        print(f"[{started_at}] Starting scheduled scraper run")
        run_master()
        finished_at = datetime.utcnow().isoformat()
        print(f"[{finished_at}] Scheduled scraper run complete. Sleeping {DEFAULT_INTERVAL_MINUTES} minutes.")
        time.sleep(interval_seconds)


if __name__ == "__main__":
    main()