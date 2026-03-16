from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Intigriti",
    feed_url="https://blog.intigriti.com/feed/",
    source_name="Intigriti",
    default_category="WebSecurity",
    report_path="scraper/reports/intigriti_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
