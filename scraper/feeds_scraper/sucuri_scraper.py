from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Sucuri Blog",
    feed_url="http://feeds.feedburner.com/sucuri/blog",
    source_name="Sucuri",
    default_category="MobileSecurity",
    report_path="scraper/reports/sucuri_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
