from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Cheesy Rumbles",
    feed_url="https://rastamouse.me/feed/",
    source_name="Cheesy Rumbles",
    default_category="RedTeam",
    report_path="scraper/reports/cheesy_rumbles_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
