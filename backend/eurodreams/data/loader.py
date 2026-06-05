"""Data loader: SQLite → pandas DataFrame with validation.

Provides:
- load_history(): Load all draws from SQLite into a DataFrame
- summary_statistics(): Compute basic stats on the DataFrame
"""

import os
import sqlite3
from typing import Any

import pandas as pd

from eurodreams.data.schema import get_db_path, init_db


class DataError(Exception):
    """Raised when data loading fails."""


def load_history(db_path: str | None = None) -> pd.DataFrame:
    """Load all historical draws from SQLite into a DataFrame.

    Validates that numbers are strictly ascending, in [1-40], dream in [1-5].

    Args:
        db_path: Path to SQLite database. Defaults to standard path.

    Returns:
        DataFrame with columns: draw_date, n1..n6, dream.

    Raises:
        DataError: If database is missing, corrupted, or validation fails.
    """
    path = db_path or get_db_path()
    if not os.path.exists(path):
        raise DataError(f"Database not found at {path}. Run 'uv run eurodreams load' first.")

    init_db(path)

    conn = sqlite3.connect(path)
    try:
        df = pd.read_sql_query("SELECT draw_date, n1, n2, n3, n4, n5, n6, dream FROM draws ORDER BY draw_date ASC", conn)

        if df.empty:
            raise DataError("Draws table is empty. Run 'uv run eurodreams load' first.")

        # Validate
        errors: list[str] = []

        for i in range(1, 7):
            col = f"n{i}"
            if df[col].min() < 1 or df[col].max() > 40:
                errors.append(f"{col} range: [{df[col].min()}, {df[col].max()}] — expected [1, 40]")

        if df["dream"].min() < 1 or df["dream"].max() > 5:
            errors.append(f"dream range: [{df['dream'].min()}, {df['dream'].max()}] — expected [1, 5]")

        # Check ascending order
        nums = df[["n1", "n2", "n3", "n4", "n5", "n6"]].values
        violations = 0
        for row in nums:
            if not all(row[i] < row[i + 1] for i in range(5)):
                violations += 1
        if violations:
            errors.append(f"{violations} row(s) have non-ascending numbers")

        if errors:
            raise DataError("Validation failed:\n" + "\n".join(errors))

        return df

    finally:
        conn.close()


def summary_statistics(df: pd.DataFrame) -> dict[str, Any]:
    """Compute basic summary statistics from a draws DataFrame.

    Args:
        df: DataFrame from load_history().

    Returns:
        Dict with total_draws, date_range, number_frequencies,
        dream_frequencies, etc.
    """
    stats: dict[str, Any] = {}
    stats["total_draws"] = len(df)
    stats["date_range"] = {
        "first": str(df["draw_date"].iloc[0]),
        "last": str(df["draw_date"].iloc[-1]),
    }

    # Frequency of each number (1-40) across all 6 positions
    all_numbers = pd.concat([df[f"n{i}"] for i in range(1, 7)])
    freq = all_numbers.value_counts().sort_index()
    freq.name = "count"
    freq.index.name = "number"
    freq_df = freq.reset_index()
    freq_df["pct"] = (freq_df["count"] / stats["total_draws"] * 100).round(2)

    stats["number_frequencies"] = freq_df.to_dict(orient="records")

    # Top 10 hot and cold
    sorted_freq = freq_df.sort_values("count", ascending=False)
    stats["hot_numbers"] = sorted_freq.head(10).to_dict(orient="records")
    stats["cold_numbers"] = sorted_freq.tail(10).to_dict(orient="records")

    # Dream frequencies
    dream_freq = df["dream"].value_counts().sort_index()
    dream_freq.name = "count"
    dream_freq.index.name = "dream"
    dream_df = dream_freq.reset_index()
    dream_df["pct"] = (dream_df["count"] / stats["total_draws"] * 100).round(2)
    stats["dream_frequencies"] = dream_df.to_dict(orient="records")

    return stats
