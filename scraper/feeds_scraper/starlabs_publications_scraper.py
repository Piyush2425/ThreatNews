from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Publications on STAR Labs",
    feed_url="https://starlabs.sg/publications/index.xml",
    source_name="STAR Labs",
    default_category="Misc",
    report_path="scraper/reports/starlabs_publications_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
