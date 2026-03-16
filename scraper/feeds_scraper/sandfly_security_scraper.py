from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Sandfly Security Blog RSS Feed",
    feed_url="https://www.sandflysecurity.com/feed/",
    source_name="Sandfly Security",
    default_category="RedTeam",
    report_path="scraper/reports/sandfly_security_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
