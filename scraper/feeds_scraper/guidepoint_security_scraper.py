from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="GuidePoint Security",
    feed_url="https://www.guidepointsecurity.com/feed/",
    source_name="GuidePoint Security",
    default_category="RedTeam",
    report_path="scraper/reports/guidepoint_security_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
