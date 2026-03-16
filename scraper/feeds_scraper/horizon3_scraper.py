from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Horizon3.ai",
    feed_url="https://www.horizon3.ai/feed/",
    source_name="Horizon3.ai",
    default_category="RedTeam",
    report_path="scraper/reports/horizon3_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
