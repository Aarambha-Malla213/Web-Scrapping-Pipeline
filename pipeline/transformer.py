"""Aggregations, stats, and derived features from cleaned data."""

import pandas as pd

from utils.logger import get_logger

logger = get_logger("DataTransformer")


class DataTransformer:
    """Transforms cleaned data into analysis-ready aggregations."""

    @staticmethod
    def book_price_by_category(df: pd.DataFrame) -> pd.DataFrame:
        """Average price per book category."""
        if df.empty:
            return pd.DataFrame()

        result = (
            df.groupby("category")
            .agg(avg_price=("price", "mean"), book_count=("title", "count"))
            .round(2)
            .sort_values("avg_price", ascending=False)
            .reset_index()
        )
        logger.info(f"Computed price stats for {len(result)} categories")
        return result

    @staticmethod
    def book_rating_distribution(df: pd.DataFrame) -> pd.DataFrame:
        """Distribution of 1-5 star ratings."""
        if df.empty:
            return pd.DataFrame()

        result = (
            df["rating"]
            .value_counts()
            .sort_index()
            .reset_index()
        )
        result.columns = ["rating", "count"]
        result["percentage"] = (result["count"] / result["count"].sum() * 100).round(1)
        logger.info("Computed rating distribution")
        return result

    @staticmethod
    def top_authors(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
        """Most quoted authors."""
        if df.empty:
            return pd.DataFrame()

        result = (
            df["author"]
            .value_counts()
            .head(top_n)
            .reset_index()
        )
        result.columns = ["author", "quote_count"]
        logger.info(f"Found top {len(result)} authors")
        return result

    @staticmethod
    def tag_frequency(df: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
        """Most common tags across all quotes."""
        if df.empty:
            return pd.DataFrame()

        # Explode comma-separated tags into individual rows
        all_tags = (
            df["tags"]
            .str.split(", ")
            .explode()
            .str.strip()
        )
        all_tags = all_tags[all_tags.str.len() > 0]

        result = (
            all_tags
            .value_counts()
            .head(top_n)
            .reset_index()
        )
        result.columns = ["tag", "frequency"]
        logger.info(f"Computed frequency for top {len(result)} tags")
        return result

    @staticmethod
    def summary_statistics(books_df: pd.DataFrame, quotes_df: pd.DataFrame) -> dict:
        """High-level numbers for the report header."""
        stats = {
            "total_books": len(books_df),
            "total_quotes": len(quotes_df),
            "avg_book_price": round(books_df["price"].mean(), 2) if not books_df.empty else 0,
            "median_book_price": round(books_df["price"].median(), 2) if not books_df.empty else 0,
            "avg_rating": round(books_df["rating"].mean(), 2) if not books_df.empty else 0,
            "unique_categories": books_df["category"].nunique() if not books_df.empty else 0,
            "unique_authors": quotes_df["author"].nunique() if not quotes_df.empty else 0,
            "books_in_stock": int(books_df["in_stock"].sum()) if not books_df.empty else 0,
        }
        logger.info("Computed summary statistics")
        return stats
