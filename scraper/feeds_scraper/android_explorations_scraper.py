from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Android Explorations",
    feed_url="http://nelenkov.blogspot.com/feeds/posts/default",
    source_name="Android Explorations",
    default_category="MobileSecurity",
    report_path="scraper/reports/android_explorations_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
