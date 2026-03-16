from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="PortSwigger Research",
    feed_url="https://portswigger.net/research/rss",
    source_name="PortSwigger Research",
    default_category="WebSecurity",
    report_path="scraper/reports/portswigger_research_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
