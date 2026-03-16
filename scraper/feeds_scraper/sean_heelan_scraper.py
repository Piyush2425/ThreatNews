from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Sean Heelan's Blog",
    feed_url="https://sean.heelan.io/feed/",
    source_name="Sean Heelan",
    default_category="WebSecurity",
    report_path="scraper/reports/sean_heelan_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
