from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="NowSecure",
    feed_url="https://www.nowsecure.com/feed/",
    source_name="NowSecure",
    default_category="MobileSecurity",
    report_path="scraper/reports/nowsecure_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
