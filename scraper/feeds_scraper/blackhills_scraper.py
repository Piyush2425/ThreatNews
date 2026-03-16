from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Black Hills Information Security",
    feed_url="https://www.blackhillsinfosec.com/feed/",
    source_name="Black Hills Information Security",
    default_category="WebSecurity",
    report_path="scraper/reports/blackhills_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
