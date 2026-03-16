from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="voidsecurity",
    feed_url="http://v0ids3curity.blogspot.com/feeds/posts/default",
    source_name="voidsecurity",
    default_category="Pwn",
    report_path="scraper/reports/voidsecurity_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
