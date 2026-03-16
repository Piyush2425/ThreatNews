from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Orange Cyberdefense (SensePost)",
    feed_url="https://sensepost.com/rss.xml",
    source_name="SensePost",
    default_category="Pwn",
    report_path="scraper/reports/sensepost_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
