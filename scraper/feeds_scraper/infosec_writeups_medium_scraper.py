from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="InfoSec Write-ups - Medium",
    feed_url="https://medium.com/feed/bugbountywriteup",
    source_name="InfoSec Write-ups Medium",
    default_category="WebSecurity",
    report_path="scraper/reports/infosec_writeups_medium_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
