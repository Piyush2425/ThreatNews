from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Lexfo's security blog",
    feed_url="https://blog.lexfo.fr/feeds/all.atom.xml",
    source_name="Lexfo",
    default_category="Pwn",
    report_path="scraper/reports/lexfo_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
