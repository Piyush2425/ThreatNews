from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="C-skills",
    feed_url="http://c-skills.blogspot.com/feeds/posts/default",
    source_name="C-skills",
    default_category="MobileSecurity",
    report_path="scraper/reports/cskills_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
