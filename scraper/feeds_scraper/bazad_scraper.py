from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="bazad.github.io",
    feed_url="https://bazad.github.io/feed.xml",
    source_name="bazad.github.io",
    default_category="MobileSecurity",
    report_path="scraper/reports/bazad_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
