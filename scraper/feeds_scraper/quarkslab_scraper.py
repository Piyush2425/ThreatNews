from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Quarkslab's blog",
    feed_url="https://blog.quarkslab.com/feeds/all.rss.xml",
    source_name="Quarkslab",
    default_category="Reverse",
    report_path="scraper/reports/quarkslab_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
