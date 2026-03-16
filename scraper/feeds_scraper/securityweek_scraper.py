from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="SecurityWeek Feed",
    feed_url="https://www.securityweek.com/feed/",
    source_name="SecurityWeek",
    default_category="Misc",
    report_path="scraper/reports/securityweek_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
