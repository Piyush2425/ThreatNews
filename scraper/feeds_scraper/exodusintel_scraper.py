from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Exodus Intelligence",
    feed_url="https://blog.exodusintel.com/feed/",
    source_name="Exodus Intelligence",
    default_category="Pwn",
    report_path="scraper/reports/exodusintel_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
