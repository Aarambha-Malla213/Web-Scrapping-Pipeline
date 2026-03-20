"""Data cleaning — handles nulls, type casting, dedup, normalization."""

import pandas as pd

from utils.logger import get_logger

logger = get_logger("DataCleaner")


class DataCleaner:
    """Cleans raw scraped data into analysis-ready DataFrames."""

    @staticmethod
    def clean_books(raw_data: list[dict]) -> pd.DataFrame:
        """Clean raw book data into an analysis-ready DataFrame."""
        if not raw_data:
            logger.warning("No book data to clean")
            return pd.DataFrame()

        df = pd.DataFrame(raw_data)
        initial_count = len(df)
        logger.info(f"Cleaning {initial_count} book records...")

        # Type casting
        df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0.0)
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0).astype(int)
        df["in_stock"] = df["in_stock"].astype(bool)

        # Text normalization
        for col in ["title", "category"]:
            df[col] = df[col].str.strip()

        # Remove nulls and duplicates
        df.dropna(subset=["title"], inplace=True)
        df.drop_duplicates(subset=["title"], keep="first", inplace=True)

        # Reset index
        df.reset_index(drop=True, inplace=True)

        removed = initial_count - len(df)
        logger.info(f"Cleaning complete: {len(df)} records kept, {removed} removed")
        return df

    @staticmethod
    def clean_quotes(raw_data: list[dict]) -> pd.DataFrame:
        """Clean raw quote data into an analysis-ready DataFrame."""
        if not raw_data:
            logger.warning("No quote data to clean")
            return pd.DataFrame()

        df = pd.DataFrame(raw_data)
        initial_count = len(df)
        logger.info(f"Cleaning {initial_count} quote records...")

        # Text normalization
        df["text"] = df["text"].str.strip()
        df["author"] = df["author"].str.strip()
        df["tags"] = df["tags"].str.strip()
        df["tag_count"] = pd.to_numeric(df["tag_count"], errors="coerce").fillna(0).astype(int)

        # Remove nulls and duplicates
        df = df[df["text"].str.len() > 0]
        df.drop_duplicates(subset=["text"], keep="first", inplace=True)

        # Reset index
        df.reset_index(drop=True, inplace=True)

        removed = initial_count - len(df)
        logger.info(f"Cleaning complete: {len(df)} records kept, {removed} removed")
        return df
