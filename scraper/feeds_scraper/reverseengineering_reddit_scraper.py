from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Reverse Engineering",
    feed_url="http://www.reddit.com/r/ReverseEngineering/.rss",
    source_name="Reddit ReverseEngineering",
    default_category="Reverse",
    report_path="scraper/reports/reverseengineering_reddit_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
