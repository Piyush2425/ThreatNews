from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Chromium Blog",
    feed_url="http://blog.chromium.org/feeds/posts/default",
    source_name="Chromium Blog",
    default_category="MobileSecurity",
    report_path="scraper/reports/chromium_blog_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
