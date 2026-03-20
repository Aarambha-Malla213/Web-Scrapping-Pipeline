"""Scraper for quotes.toscrape.com"""

from typing import Any

from bs4 import BeautifulSoup
from tqdm import tqdm

import config
from scrapers.base_scraper import BaseScraper


class QuotesScraper(BaseScraper):
    """Scrapes quote data from quotes.toscrape.com."""

    def __init__(self):
        super().__init__(name="QuotesScraper")

    def _parse_quote_block(self, block: BeautifulSoup) -> dict[str, Any]:
        text_tag = block.select_one(".text")
        text = text_tag.text.strip().strip("\u201c\u201d") if text_tag else ""

        try:
            author = block.select_one(".author").text.strip()
        except AttributeError:
            author = "Unknown"

        tag_elements = block.select(".tag")
        tags = [tag.text.strip() for tag in tag_elements]

        return {
            "text": text,
            "author": author,
            "tags": ", ".join(tags),
            "tag_count": len(tags),
        }

    def scrape(self) -> list[dict[str, Any]]:
        quotes = []
        page_num = 1

        # First, determine roughly how many pages there are
        self.logger.info("Discovering total pages...")

        # Tqdm progress bar is nice but let's just use a simple while loop
        print("Scraping quotes...", end="", flush=True)

        while True:
            url = config.QUOTES_BASE_URL.format(page=page_num)
            html = self.fetch_page(url)

            if not html:
                self.logger.warning(f"Skipping page {page_num} (fetch failed)")
                break

            soup = BeautifulSoup(html, "lxml")
            quote_blocks = soup.select(".quote")

            if not quote_blocks:
                break  # No more quotes — we've reached the end

            for b in quote_blocks:
                quotes.append(self._parse_quote_block(b))

            # Check for next page
            print(".", end="", flush=True)
            page_num += 1

        print() # newline
        self.logger.info(f"Scraped {len(quotes)} quotes from {page_num} pages")
        return quotes
