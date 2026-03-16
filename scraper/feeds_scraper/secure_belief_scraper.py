from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Secure Belief",
    feed_url="http://amolnaik4.blogspot.com/feeds/posts/default",
    source_name="Secure Belief",
    default_category="RedTeam",
    report_path="scraper/reports/secure_belief_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
