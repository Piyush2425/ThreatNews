from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Insinuator.net",
    feed_url="http://www.insinuator.net/feed/",
    source_name="Insinuator",
    default_category="Pwn",
    report_path="scraper/reports/insinuator_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
