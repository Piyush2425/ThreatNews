from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="rtl-sdr.com",
    feed_url="http://www.rtl-sdr.com/feed/",
    source_name="rtl-sdr.com",
    default_category="WirelessSecurity",
    report_path="scraper/reports/rtlsdr_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
