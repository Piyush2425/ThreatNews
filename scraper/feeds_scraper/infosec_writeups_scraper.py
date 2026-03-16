from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="InfoSec Write-ups - Medium",
    feed_url="https://infosecwriteups.com/feed",
    source_name="InfoSec Write-ups",
    default_category="Misc",
    report_path="scraper/reports/infosec_writeups_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
