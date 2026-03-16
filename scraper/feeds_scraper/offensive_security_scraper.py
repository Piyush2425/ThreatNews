from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Blog & What's New | Offensive Security",
    feed_url="http://www.offensive-security.com/blog/feed/",
    source_name="Offensive Security",
    default_category="Misc",
    report_path="scraper/reports/offensive_security_latest.json",
    fallback_urls=[
        "https://www.offensive-security.com/feed/",
        "https://www.offsec.com/feed/",
    ],
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
