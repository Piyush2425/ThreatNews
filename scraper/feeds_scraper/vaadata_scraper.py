from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="VAADATA – Ethical Hacking Services",
    feed_url="https://www.vaadata.com/blog/feed/",
    source_name="VAADATA",
    default_category="WebSecurity",
    report_path="scraper/reports/vaadata_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
