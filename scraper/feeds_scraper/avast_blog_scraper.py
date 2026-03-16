from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="blog.avast.com EN",
    feed_url="https://blog.avast.com/feed/",
    source_name="Avast Blog",
    default_category="Reverse",
    report_path="scraper/reports/avast_blog_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
