from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="The Akamai Blog",
    feed_url="https://feeds.feedburner.com/akamai/blog",
    source_name="Akamai Blog",
    default_category="WebSecurity",
    report_path="scraper/reports/akamai_blog_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
