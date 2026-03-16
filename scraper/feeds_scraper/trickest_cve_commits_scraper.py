from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Recent Commits to cve:main",
    feed_url="https://github.com/trickest/cve/commits/main.atom",
    source_name="Trickest CVE Commits",
    default_category="Misc",
    report_path="scraper/reports/trickest_cve_commits_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
