from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Project Zero",
    feed_url="http://googleprojectzero.blogspot.com/feeds/posts/default",
    source_name="Project Zero",
    default_category="Pwn",
    report_path="scraper/reports/projectzero_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
