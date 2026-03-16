from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="daniel.haxx.se",
    feed_url="https://daniel.haxx.se/blog/feed/",
    source_name="daniel.haxx.se",
    default_category="WebSecurity",
    report_path="scraper/reports/daniel_haxx_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
