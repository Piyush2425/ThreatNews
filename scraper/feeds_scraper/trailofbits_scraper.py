from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Trail of Bits Blog",
    feed_url="https://blog.trailofbits.com/feed/",
    source_name="Trail of Bits",
    default_category="Research",
    report_path="scraper/reports/trailofbits_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
