"""Base scraper class — handles sessions, retries, rate limiting, etc."""

import random
import time
from abc import ABC, abstractmethod
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

import config
from utils.logger import get_logger


class BaseScraper(ABC):
    """Base class that all scrapers inherit from."""

    def __init__(self, name: str = "BaseScraper"):
        self.name = name
        self.logger = get_logger(name)
        self.session = self._create_session()
        self.request_count = 0

    def _create_session(self) -> requests.Session:
        s = requests.Session()
        
        # simple retry logic
        retries = Retry(
            total=config.MAX_RETRIES,
            backoff_factor=config.BACKOFF_FACTOR,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        
        s.mount("https://", HTTPAdapter(max_retries=retries))
        s.mount("http://", HTTPAdapter(max_retries=retries))
        return s

    def _get_random_headers(self) -> dict[str, str]:
        return {
            "User-Agent": random.choice(config.USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
        }

    def fetch_page(self, url: str) -> str | None:
        """Fetch a page, returns HTML string or None on failure."""
        # Rate limiting
        if self.request_count > 0:
            time.sleep(config.RATE_LIMIT_DELAY)

        try:
            res = self.session.get(
                url, headers=self._get_random_headers(), timeout=config.REQUEST_TIMEOUT
            )
            res.raise_for_status()
            self.request_count += 1
            return res.text
        except Exception as e:
            self.logger.error(f"Failed to fetch {url}: {e}")
            return None

    @abstractmethod
    def scrape(self) -> list[dict[str, Any]]:
        """Subclasses implement this with their scraping logic."""
        ...

    def run(self) -> list[dict[str, Any]]:
        """Run the scraper and return collected data."""
        self.logger.info(f"Starting {self.name}...")
        start_time = time.time()

        data = self.scrape()

        elapsed = time.time() - start_time
        self.logger.info(
            f"Completed {self.name}: {len(data)} records "
            f"in {elapsed:.1f}s ({self.request_count} requests)"
        )
        return data
