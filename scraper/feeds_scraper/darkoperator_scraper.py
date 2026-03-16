from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Shell is Only the Beginning",
    feed_url="https://www.darkoperator.com/blog?format=rss",
    source_name="Darkoperator",
    default_category="RedTeam",
    report_path="scraper/reports/darkoperator_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
