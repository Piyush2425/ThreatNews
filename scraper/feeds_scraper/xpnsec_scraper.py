from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="XPN InfoSec Blog",
    feed_url="https://blog.xpnsec.com/rss/",
    source_name="XPN InfoSec",
    default_category="RedTeam",
    report_path="scraper/reports/xpnsec_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
