from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Shubham Shah",
    feed_url="https://shubs.io/rss/",
    source_name="Shubham Shah",
    default_category="WebSecurity",
    report_path="scraper/reports/shubham_shah_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
