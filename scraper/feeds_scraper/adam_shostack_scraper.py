from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Adam Shostack & friends",
    feed_url="https://adam.shostack.org/blog/feed/",
    source_name="Adam Shostack",
    default_category="WebSecurity",
    report_path="scraper/reports/adam_shostack_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
