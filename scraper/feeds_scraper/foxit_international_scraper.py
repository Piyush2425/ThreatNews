from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Fox-IT International blog",
    feed_url="http://blog.fox-it.com/feed/",
    source_name="Fox-IT",
    default_category="RedTeam",
    report_path="scraper/reports/foxit_international_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
