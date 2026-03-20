# Web Scraper Pipeline

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

An ETL pipeline that scrapes book and quote data from public websites, processes it through a cleaning/transformation layer, persists to SQLite, and spits out a PDF report with charts.

Built this to practice building modular data pipelines — each component (scraper, cleaner, DB, report generator) is decoupled and can be extended independently.

---

## What it does

1. **Scrapes** books from [books.toscrape.com](http://books.toscrape.com) and quotes from [quotes.toscrape.com](http://quotes.toscrape.com)
2. **Cleans** the data — deduplication, type casting, null handling
3. **Stores** everything in a local SQLite database
4. **Generates** a PDF report with bar charts, pie charts, and summary stats

Other things worth noting:
- Retry with exponential backoff on failed requests
- User-agent rotation and rate limiting to be polite
- Progress bars so you know it's not frozen
- Colored terminal output + file logging

---

## Project Structure

```
web_scraper_pipeline/
├── main.py                  # CLI entry point
├── config.py                # URLs, paths, settings
├── scrapers/
│   ├── base_scraper.py      # Abstract base with retry/rate-limit logic
│   ├── books_scraper.py     # books.toscrape.com
│   └── quotes_scraper.py    # quotes.toscrape.com
├── pipeline/
│   ├── cleaner.py           # Data cleaning
│   └── transformer.py       # Aggregations and stats
├── database/
│   └── db_manager.py        # SQLite operations
├── reports/
│   └── report_generator.py  # PDF with matplotlib charts
├── utils/
│   └── logger.py            # Logging setup
└── output/                  # Generated at runtime (gitignored)
```

---

## Setup

```bash
git clone https://github.com/YOUR_USERNAME/web-scraper-pipeline.git
cd web-scraper-pipeline

python -m venv .venv
source .venv/bin/activate       # Linux/Mac
.venv\Scripts\activate          # Windows

pip install -r requirements.txt
```

## Usage

```bash
# full pipeline
python main.py --all

# just scrape and store
python main.py --scrape

# generate report from existing data
python main.py --report
```

The output goes to `output/` — you'll get `scraper_data.db` (SQLite) and `report.pdf`.

---

## Configuration

Everything's in `config.py`:

| Setting | Default | Description |
|---------|---------|-------------|
| `RATE_LIMIT_DELAY` | `0.5s` | Delay between requests |
| `MAX_RETRIES` | `3` | Retry attempts on failure |
| `BACKOFF_FACTOR` | `2` | Exponential backoff multiplier |
| `REQUEST_TIMEOUT` | `15s` | Request timeout |

---

## Tech Stack

- **requests** + **BeautifulSoup4** for scraping
- **pandas** for data processing
- **matplotlib** + **fpdf2** for report generation
- **SQLite** for storage
- **tqdm** for progress bars

---

## Adding a new data source

1. Create a scraper in `scrapers/` that extends `BaseScraper`
2. Add cleaning logic in `pipeline/cleaner.py`
3. Add a table in `database/db_manager.py`
4. Optionally add charts in `reports/report_generator.py`
5. Hook it up in `main.py`

---

## License

MIT
