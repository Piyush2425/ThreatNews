from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="AppSec-Labs | Application Security",
    feed_url="https://appsec-labs.com/blog/feed/",
    source_name="AppSec-Labs",
    default_category="MobileSecurity",
    report_path="scraper/reports/appsec_labs_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
