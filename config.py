"""Pipeline configuration."""

import os

# paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
DB_PATH = os.path.join(OUTPUT_DIR, "scraper_data.db")
REPORT_PATH = os.path.join(OUTPUT_DIR, "report.pdf")
LOG_PATH = os.path.join(OUTPUT_DIR, "pipeline.log")

# URLs
BOOKS_BASE_URL = "https://books.toscrape.com/catalogue/page-{page}.html"
BOOKS_DETAIL_BASE = "https://books.toscrape.com/catalogue/"
QUOTES_BASE_URL = "https://quotes.toscrape.com/page/{page}/"

# scraper settings
REQUEST_TIMEOUT = 15            # seconds
RATE_LIMIT_DELAY = 0.5          # seconds between requests
MAX_RETRIES = 3                 # retry attempts on failure
BACKOFF_FACTOR = 2              # exponential backoff multiplier

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0",
]

# database
BOOKS_TABLE = "books"
QUOTES_TABLE = "quotes"

# report
REPORT_TITLE = "Web Scraper Pipeline — Data Report"
REPORT_AUTHOR = "Web Scraper Pipeline"
CHART_STYLE = "seaborn-v0_8-darkgrid"
CHART_DPI = 150
