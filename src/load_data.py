"""
load_data.py
Helpers for loading the raw flight data (BTS on-time data, Kaggle mirror).
"""
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

# ---------- Paths ----------
# This file lives in <project>/src/, so the project root is one folder up.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
RAW_FILE = RAW_DIR / "Combined_Flights_2022.parquet"
# The Kaggle mirror covers Jan–Jul 2022 only (checked with value_counts on Month).
# July = peak summer travel, largest month in the file.
ANALYSIS_MONTH = 7


def describe_raw_file(path: Path = RAW_FILE) -> None:
    """Print size, row count and column list WITHOUT loading the data."""
    pf = pq.ParquetFile(path)
    size_mb = path.stat().st_size / 1024**2

    print(f"File    : {path.name}")
    print(f"Size    : {size_mb:,.1f} MB")
    print(f"Rows    : {pf.metadata.num_rows:,}")
    print(f"Columns : {pf.metadata.num_columns}")
    print("-" * 55)
    for i, field in enumerate(pf.schema_arrow, start=1):
        print(f"{i:>3}. {field.name:<40} {field.type}")


def load_flights(path: Path = RAW_FILE, columns=None, month=None) -> pd.DataFrame:
    """
    Load flights from the parquet file.
    columns : list of column names to load (None = all columns)
    month   : 1-12 to load just that month (None = whole year)
    """
    filters = [("Month", "==", month)] if month is not None else None
    return pd.read_parquet(path, columns=columns, filters=filters)


if __name__ == "__main__":
    describe_raw_file()

    print()
    flights = load_flights(month=ANALYSIS_MONTH)
    print(f"Month {ANALYSIS_MONTH} of 2022 — rows loaded: {len(flights):,}")
    print(flights.head(3).T)