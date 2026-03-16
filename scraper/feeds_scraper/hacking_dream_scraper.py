from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Hacking Dream",
    feed_url="https://www.hackingdream.net/feeds/posts/default?alt=rss",
    source_name="Hacking Dream",
    default_category="RedTeam",
    report_path="scraper/reports/hacking_dream_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
