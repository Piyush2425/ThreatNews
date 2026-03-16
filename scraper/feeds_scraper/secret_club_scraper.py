from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="secret club",
    feed_url="https://secret.club/feed.xml",
    source_name="secret club",
    default_category="Pwn",
    report_path="scraper/reports/secret_club_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
