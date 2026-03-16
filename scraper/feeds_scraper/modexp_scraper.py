from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="modexp",
    feed_url="https://modexp.wordpress.com/feed/",
    source_name="modexp",
    default_category="Pwn",
    report_path="scraper/reports/modexp_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
