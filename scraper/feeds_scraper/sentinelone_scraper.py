from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="SentinelOne",
    feed_url="https://www.sentinelone.com/feed/",
    source_name="SentinelOne",
    default_category="Reverse",
    report_path="scraper/reports/sentinelone_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
