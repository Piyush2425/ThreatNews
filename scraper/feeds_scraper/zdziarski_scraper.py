from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Zdziarski",
    feed_url="http://www.zdziarski.com/blog/?feed=rss2",
    source_name="Zdziarski",
    default_category="MobileSecurity",
    report_path="scraper/reports/zdziarski_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
