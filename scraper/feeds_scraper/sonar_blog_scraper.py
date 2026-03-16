from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Sonar Blog",
    feed_url="https://www.sonarsource.com/rss.xml",
    source_name="SonarSource",
    default_category="WebSecurity",
    report_path="scraper/reports/sonar_blog_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
