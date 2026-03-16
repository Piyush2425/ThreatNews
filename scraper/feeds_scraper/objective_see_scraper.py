from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Objective-See's Blog",
    feed_url="https://objective-see.com/rss.xml",
    source_name="Objective-See",
    default_category="Pwn",
    report_path="scraper/reports/objective_see_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
