from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Flexera Blog - Feed (SecuniaResearch)",
    feed_url="http://feeds.feedburner.com/SecuniaResearch",
    source_name="Flexera / Secunia Research",
    default_category="Pwn",
    report_path="scraper/reports/secuniaresearch_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
