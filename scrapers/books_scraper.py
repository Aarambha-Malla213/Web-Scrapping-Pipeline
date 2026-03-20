"""Scraper for books.toscrape.com"""

from typing import Any

from bs4 import BeautifulSoup
from tqdm import tqdm

import config
from scrapers.base_scraper import BaseScraper


class BooksScraper(BaseScraper):
    """Scrapes book data from books.toscrape.com."""

    RATING_MAP = {
        "One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5,
    }

    def __init__(self):
        super().__init__(name="BooksScraper")

    def _parse_book_card(self, card: BeautifulSoup, category: str = "General") -> dict[str, Any]:
        """Extract data from a single book card element."""
        title_tag = card.select_one("h3 a")
        title = title_tag["title"] if title_tag else "Unknown"

        price_text = card.select_one(".price_color")
        price = price_text.text.strip().replace("£", "").replace("Â", "") if price_text else "0"

        rating_tag = card.select_one(".star-rating")
        rating_class = rating_tag["class"][1] if rating_tag else "Zero"
        rating = self.RATING_MAP.get(rating_class, 0)

        availability_tag = card.select_one(".availability")
        in_stock = "in stock" in (availability_tag.text.strip().lower() if availability_tag else "")

        return {
            "title": title,
            "price": price,
            "rating": rating,
            "in_stock": in_stock,
            "category": category,
        }

    def _get_total_pages(self) -> int:
        html = self.fetch_page(config.BOOKS_BASE_URL.format(page=1))
        if not html:
            return 0

        soup = BeautifulSoup(html, "lxml")
        pager = soup.select_one(".pager .current")
        if pager:
            # Text like "Page 1 of 50"
            parts = pager.text.strip().split()
            return int(parts[-1]) if parts else 1
        return 1

    def _scrape_categories(self) -> dict[str, str]:
        """Get category name -> URL mapping from the sidebar."""
        html = self.fetch_page("https://books.toscrape.com/")
        categories = {}
        if not html:
            return categories

        soup = BeautifulSoup(html, "lxml")
        sidebar_links = soup.select(".side_categories ul li ul li a")
        for link in sidebar_links:
            name = link.text.strip()
            href = "https://books.toscrape.com/" + link["href"]
            categories[name] = href

        return categories

    def scrape(self) -> list[dict[str, Any]]:
        books = []
        total_pages = self._get_total_pages()

        if total_pages == 0:
            self.logger.error("Could not determine total pages. Aborting.")
            return books

        self.logger.info(f"Found {total_pages} pages to scrape")

        # Scrape category mapping first
        categories = self._scrape_categories()
        self.logger.info(f"Found {len(categories)} categories")

        # Scrape main catalogue pages
        for page_num in tqdm(range(1, total_pages + 1), desc="📚 Scraping books", unit="page"):
            url = config.BOOKS_BASE_URL.format(page=page_num)
            html = self.fetch_page(url)

            if not html:
                self.logger.warning(f"Skipping page {page_num} (fetch failed)")
                continue

            soup = BeautifulSoup(html, "lxml")
            book_cards = soup.select("article.product_pod")

            for card in book_cards:
                book = self._parse_book_card(card)
                books.append(book)

        # Now enrich with real categories by scraping category pages
        category_books = {}
        for cat_name, cat_url in tqdm(categories.items(), desc="🏷️  Mapping categories", unit="cat"):
            html = self.fetch_page(cat_url)
            if not html:
                continue
            soup = BeautifulSoup(html, "lxml")
            for card in soup.select("article.product_pod"):
                title_tag = card.select_one("h3 a")
                if title_tag:
                    category_books[title_tag["title"]] = cat_name

        # Apply categories to books
        for book in books:
            if book["title"] in category_books:
                book["category"] = category_books[book["title"]]

        self.logger.info(f"Scraped {len(books)} books total")
        return books
