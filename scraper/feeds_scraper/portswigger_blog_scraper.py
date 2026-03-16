from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="PortSwigger Blog",
    feed_url="https://portswigger.net/blog/rss",
    source_name="PortSwigger Blog",
    default_category="WebSecurity",
    report_path="scraper/reports/portswigger_blog_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
