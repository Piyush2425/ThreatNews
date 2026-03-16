from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="NVISO Labs",
    feed_url="https://blog.nviso.eu/feed/",
    source_name="NVISO Labs",
    default_category="RedTeam",
    report_path="scraper/reports/nviso_labs_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
