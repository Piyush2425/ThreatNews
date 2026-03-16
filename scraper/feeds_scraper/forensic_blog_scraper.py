from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="forensic blog",
    feed_url="http://forensics.spreitzenbarth.de/feed/",
    source_name="forensic blog",
    default_category="MobileSecurity",
    report_path="scraper/reports/forensic_blog_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
