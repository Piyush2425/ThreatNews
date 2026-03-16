from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Team82 Disclosure Dashboard",
    feed_url="https://claroty.com/team82/disclosure-dashboard/feed/atom",
    source_name="Team82 Disclosure Dashboard",
    default_category="WebSecurity",
    report_path="scraper/reports/team82_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
