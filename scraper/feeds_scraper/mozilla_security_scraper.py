from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Mozilla Security Blog",
    feed_url="http://blog.mozilla.org/security/feed/",
    source_name="Mozilla Security",
    default_category="WebSecurity",
    report_path="scraper/reports/mozilla_security_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
