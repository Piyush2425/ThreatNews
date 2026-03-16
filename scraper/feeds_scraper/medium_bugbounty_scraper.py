from _generic_feed_scraper import FeedConfig, run_scraper

CONFIG = FeedConfig(
    feed_name="Bug Bounty in InfoSec Write-ups on Medium",
    feed_url="https://medium.com/feed/bugbountywriteup/tagged/bug-bounty",
    source_name="InfoSec Write-ups Medium",
    default_category="RedTeam",
    report_path="scraper/reports/medium_bugbounty_latest.json",
)


if __name__ == "__main__":
    run_scraper(CONFIG, limit=20)
