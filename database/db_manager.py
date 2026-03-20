"""SQLite database layer — table creation, bulk inserts, queries."""

import os
import sqlite3

import pandas as pd

import config
from utils.logger import get_logger

logger = get_logger("DatabaseManager")


class DatabaseManager:
    """
    Wraps SQLite operations. Use as context manager:

        with DatabaseManager() as db:
            db.save_books(df)
    """

    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.DB_PATH
        self.connection = None
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def connect(self):
        """Open connection."""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.execute("PRAGMA journal_mode=WAL")
        logger.info(f"Connected to database: {self.db_path}")

    def close(self):
        if self.connection:
            self.connection.close()
            self.connection = None

    def _create_tables(self) -> None:
        """Create tables if they don't exist."""
        cursor = self.connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT NOT NULL,
                price       REAL NOT NULL,
                rating      INTEGER NOT NULL,
                in_stock    BOOLEAN NOT NULL,
                category    TEXT,
                created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quotes (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                text        TEXT NOT NULL,
                author      TEXT NOT NULL,
                tags        TEXT,
                tag_count   INTEGER DEFAULT 0,
                created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        self.connection.commit()

    def save_books(self, df: pd.DataFrame) -> int:
        """Write books df to the database (replaces existing data)."""
        self._create_tables()

        # Clear existing data for fresh load
        self.connection.execute(f"DELETE FROM {config.BOOKS_TABLE}")

        records = df.to_dict("records")
        cursor = self.connection.cursor()

        cursor.executemany(
            f"""INSERT INTO {config.BOOKS_TABLE} (title, price, rating, in_stock, category)
                VALUES (:title, :price, :rating, :in_stock, :category)""",
            records,
        )

        self.connection.commit()
        count = cursor.rowcount
        logger.info(f"Saved {len(records)} books to database")
        return len(records)

    def save_quotes(self, df: pd.DataFrame) -> int:
        """Write quotes df to the database (replaces existing data)."""
        self._create_tables()

        # Clear existing data for fresh load
        self.connection.execute(f"DELETE FROM {config.QUOTES_TABLE}")

        records = df.to_dict("records")
        cursor = self.connection.cursor()

        cursor.executemany(
            f"""INSERT INTO {config.QUOTES_TABLE} (text, author, tags, tag_count)
                VALUES (:text, :author, :tags, :tag_count)""",
            records,
        )

        self.connection.commit()
        return len(records)

    def load_books(self) -> pd.DataFrame:
        self._create_tables()
        return pd.read_sql_query(f"SELECT * FROM {config.BOOKS_TABLE}", self.connection)

    def load_quotes(self) -> pd.DataFrame:
        self._create_tables()
        return pd.read_sql_query(f"SELECT * FROM {config.QUOTES_TABLE}", self.connection)

    def get_table_counts(self) -> dict[str, int]:
        self._create_tables()
        cursor = self.connection.cursor()

        counts = {}
        for table in [config.BOOKS_TABLE, config.QUOTES_TABLE]:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            counts[table] = cursor.fetchone()[0]

        return counts
