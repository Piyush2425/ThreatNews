from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="API Security News",
    feed_url="https://apisecurity.io/feed/index.xml",
    source_name="API Security News",
    default_category="WebSecurity",
    report_path="scraper/reports/apisecurity_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
