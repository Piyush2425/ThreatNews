from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="SpiderLabs Blog from Trustwave",
    feed_url="https://www.trustwave.com/en-us/rss/spiderlabs-blog/",
    source_name="Trustwave SpiderLabs",
    default_category="RedTeam",
    report_path="scraper/reports/spiderlabs_trustwave_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
