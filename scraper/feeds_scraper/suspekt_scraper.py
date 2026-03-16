from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="SuspeK",
    feed_url="https://www.suspekt.org/feed/",
    source_name="SuspeK",
    default_category="Misc",
    report_path="scraper/reports/suspekt_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
