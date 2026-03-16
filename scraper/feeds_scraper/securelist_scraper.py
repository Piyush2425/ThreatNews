from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Securelist",
    feed_url="http://www.securelist.com/en/rss/allupdates",
    source_name="Securelist",
    default_category="RedTeam",
    report_path="scraper/reports/securelist_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
