from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="ElcomSoft blog",
    feed_url="http://blog.elcomsoft.com/feed/",
    source_name="ElcomSoft",
    default_category="MobileSecurity",
    report_path="scraper/reports/elcomsoft_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
