from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Security Simplified!!!",
    feed_url="http://nileshkapoor.blogspot.com/feeds/posts/default",
    source_name="Nilesh Kapoor",
    default_category="MobileSecurity",
    report_path="scraper/reports/nileshkapoor_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
