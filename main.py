import argparse
import os
import sys
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from database.db_manager import DatabaseManager
from pipeline.cleaner import DataCleaner
from pipeline.transformer import DataTransformer
from reports.report_generator import ReportGenerator
from scrapers.books_scraper import BooksScraper
from scrapers.quotes_scraper import QuotesScraper
from utils.logger import get_logger

logger = get_logger("Main")




def scrape_data() -> tuple[list[dict], list[dict]]:
    """Run all scrapers and return raw data."""
    logger.info("Scraping data...")

    books_scraper = BooksScraper()
    books_data = books_scraper.run()

    quotes_scraper = QuotesScraper()
    quotes_data = quotes_scraper.run()

    return books_data, quotes_data


def clean_and_store(books_data: list[dict], quotes_data: list[dict]) -> None:
    """Clean raw data and persist to SQLite."""
    logger.info("Cleaning and storing data...")

    # Clean
    cleaner = DataCleaner()
    books_df = cleaner.clean_books(books_data)
    quotes_df = cleaner.clean_quotes(quotes_data)

    # Store
    with DatabaseManager() as db:
        db.save_books(books_df)
        db.save_quotes(quotes_df)

        counts = db.get_table_counts()
        logger.info(f"Database summary: {counts}")


def generate_report() -> str:
    """Build PDF report from whatever's in the database."""
    logger.info("Generating report...")

    with DatabaseManager() as db:
        books_df = db.load_books()
        quotes_df = db.load_quotes()

    if books_df.empty and quotes_df.empty:
        logger.error(
            "No data found in database. Run with --scrape first."
        )
        return ""

    # Transform
    transformer = DataTransformer()
    price_by_cat = transformer.book_price_by_category(books_df)
    rating_dist = transformer.book_rating_distribution(books_df)
    top_auth = transformer.top_authors(quotes_df)
    tag_freq = transformer.tag_frequency(quotes_df)
    summary = transformer.summary_statistics(books_df, quotes_df)

    # Generate PDF
    report_gen = ReportGenerator()
    report_path = report_gen.generate(
        summary_stats=summary,
        price_by_category=price_by_cat,
        rating_distribution=rating_dist,
        top_authors=top_auth,
        tag_frequency=tag_freq,
    )

    return report_path


def run_full_pipeline() -> None:
    """Run the whole thing end-to-end."""
    start_time = time.time()

    logger.info("Starting pipeline...")

    # Scrape
    books_data, quotes_data = scrape_data()

    # Clean & Store
    clean_and_store(books_data, quotes_data)

    # Report
    report_path = generate_report()

    elapsed = time.time() - start_time
    logger.info(f"Done in {elapsed:.1f}s")
    logger.info(f"Database:   {config.DB_PATH}")
    if report_path:
        logger.info(f"Report:     {report_path}")
    logger.info(f"Log:        {config.LOG_PATH}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Web Scraper Pipeline")
    parser.add_argument("--all", action="store_true", help="Run full pipeline")
    parser.add_argument("--scrape", action="store_true", help="Scrape and store data")
    parser.add_argument("--report", action="store_true", help="Generate PDF report from DB")
    return parser.parse_args()


def main():
    args = parse_args()

    # Ensure output directory exists
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)

    if args.all:
        run_full_pipeline()
    elif args.scrape and args.report:
        books_data, quotes_data = scrape_data()
        clean_and_store(books_data, quotes_data)
        generate_report()
    elif args.scrape:
        books_data, quotes_data = scrape_data()
        clean_and_store(books_data, quotes_data)
    elif args.report:
        generate_report()
    else:
        # Default: run full pipeline
        run_full_pipeline()


if __name__ == "__main__":
    main()
