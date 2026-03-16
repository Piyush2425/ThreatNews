from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Offensive OSINT",
    feed_url="https://www.offensiveosint.io/rss/",
    source_name="Offensive OSINT",
    default_category="WebSecurity",
    report_path="scraper/reports/offensive_osint_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
