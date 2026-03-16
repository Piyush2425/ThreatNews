from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Blog - Praetorian",
    feed_url="https://www.praetorian.com/blog/feed",
    source_name="Praetorian",
    default_category="WebSecurity",
    report_path="scraper/reports/praetorian_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
