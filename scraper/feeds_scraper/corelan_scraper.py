from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Corelan Cybersecurity Research",
    feed_url="https://www.corelan.be/index.php/feed/",
    source_name="Corelan",
    default_category="MobileSecurity",
    report_path="scraper/reports/corelan_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
