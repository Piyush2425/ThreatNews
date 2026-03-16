from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="VMRay",
    feed_url="https://www.vmray.com/feed/",
    source_name="VMRay",
    default_category="Reverse",
    report_path="scraper/reports/vmray_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
