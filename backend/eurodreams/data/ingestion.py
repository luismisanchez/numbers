"""CSV download, parsing, and SQLite storage for EuroDreams draw data.

Provides:
- fetch_csv(): Download CSV from the Lotoideas Google Sheets URL
- parse_draws(): Parse raw CSV text into structured draw records
- store_draws(): INSERT/UPDATE draws in SQLite with provenance tracking
- ingest(): Full pipeline: download → parse → store
"""

import csv
import io
import os
import time
from datetime import datetime, timezone
from typing import Any

from eurodreams.data.schema import init_db, get_db_path

# Google Sheets CSV URL (same source as the JS engine)
CSV_URL = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vTZzm-CTUj3li4EdfW1ImthPdc0AGIymq8tbuwPiqjW0OL4F1MWO5G6PfPEtNvLJcY8MpJo4apayTip"
    "/pub?output=csv"
)

PARSER_VERSION = "0.1.0"

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data")

PARSER_VERSION = "0.1.0"


class IngestionError(Exception):
    """Raised when data ingestion fails."""


def fetch_csv(url: str | None = None) -> str:
    """Download the EuroDreams CSV from Google Sheets.

    Args:
        url: CSV source URL. Defaults to the Lotoideas sheet.

    Returns:
        Raw CSV text content.

    Raises:
        IngestionError: If download fails.
    """
    import urllib.request

    source = url or CSV_URL
    try:
        req = urllib.request.Request(source, headers={"User-Agent": "eurodreams/0.1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8-sig")
        return raw
    except Exception as e:
        raise IngestionError(f"Failed to download CSV from {source}: {e}")


def parse_draws(csv_text: str) -> list[dict[str, Any]]:
    """Parse raw CSV text into a list of draw records.

    The CSV has columns: FECHA, COMB. GANADORA (label), n1, n2, n3, n4, n5, n6, SUEÑO
    Column indices: 0=FECHA, 1-6=numbers, 7=SUEÑO

    Args:
        csv_text: Raw CSV content.

    Returns:
        List of dicts with keys: draw_date, n1..n6, dream.

    Raises:
        IngestionError: If parsing or validation fails.
    """
    reader = csv.reader(io.StringIO(csv_text))
    try:
        header = next(reader)
    except StopIteration:
        raise IngestionError("CSV is empty")

    if not header or len(header) < 8:
        raise IngestionError(f"CSV has unexpected column count: {len(header) if header else 0}")

    draws: list[dict[str, Any]] = []
    errors: list[str] = []

    for row_idx, row in enumerate(reader, start=2):  # row 1 = header
        try:
            if len(row) < 8:
                errors.append(f"Row {row_idx}: expected 8 columns, got {len(row)}")
                continue

            # Column 0: FECHA (draw_date)
            draw_date = row[0].strip()

            # Columns 1-6: numbers
            nums: list[int] = []
            for offset in range(6):
                val = int(row[1 + offset].strip())
                if not (1 <= val <= 40):
                    raise ValueError(f"n{offset+1}={val} out of range [1, 40]")
                nums.append(val)

            # Validate ascending
            if not all(nums[i] < nums[i + 1] for i in range(5)):
                raise ValueError(
                    f"Numbers not strictly ascending: {nums}"
                )

            # Column 7: SUEÑO (dream)
            dream = int(row[7].strip())
            if not (1 <= dream <= 5):
                raise ValueError(f"dream={dream} out of range [1, 5]")

            mapped = {
                "draw_date": draw_date,
                "n1": nums[0],
                "n2": nums[1],
                "n3": nums[2],
                "n4": nums[3],
                "n5": nums[4],
                "n6": nums[5],
                "dream": dream,
            }
            draws.append(mapped)

        except ValueError as e:
            errors.append(f"Row {row_idx}: {e}")

    if not draws:
        raise IngestionError(
            f"No valid draws parsed. Errors: {'; '.join(errors[:5])}"
            + ("..." if len(errors) > 5 else "")
        )

    if errors:
        print(f"Warning: {len(errors)} row(s) skipped during parsing")

    return draws


def store_draws(draws: list[dict[str, Any]], source_url: str | None = None) -> int:
    """Insert or update draws in the SQLite database.

    Writes a provenance record logging the ingestion batch.

    Args:
        draws: List of parsed draw records.
        source_url: Source URL for provenance. Defaults to CSV_URL.

    Returns:
        Number of draws stored.
    """
    conn = init_db()
    cursor = conn.cursor()
    inserted = 0

    for draw in draws:
        cursor.execute(
            """INSERT OR REPLACE INTO draws
               (draw_date, n1, n2, n3, n4, n5, n6, dream)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                draw["draw_date"],
                draw["n1"],
                draw["n2"],
                draw["n3"],
                draw["n4"],
                draw["n5"],
                draw["n6"],
                draw["dream"],
            ),
        )
        inserted += cursor.rowcount

    # Record provenance
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cursor.execute(
        """INSERT INTO provenance (source_url, retrieved_at, parser_version, total_draws)
           VALUES (?, ?, ?, ?)""",
        (source_url or CSV_URL, now, PARSER_VERSION, inserted),
    )

    conn.commit()
    conn.close()
    return inserted


def save_seed_csv(csv_text: str) -> str:
    """Save the raw CSV as a seed file in the repo.

    Args:
        csv_text: Raw CSV content.

    Returns:
        Path to the saved seed file.
    """
    seed_dir = os.path.join(DATA_DIR, "seed")
    os.makedirs(seed_dir, exist_ok=True)
    seed_path = os.path.join(seed_dir, "historical.csv")
    with open(seed_path, "w") as f:
        f.write(csv_text)
    return seed_path


def ingest(url: str | None = None, save_seed: bool = True) -> dict[str, Any]:
    """Full ingestion pipeline: download → parse → store.

    Args:
        url: Optional custom CSV URL.
        save_seed: Whether to save a copy of the CSV as seed data.

    Returns:
        Dict with keys: draws_count, provenance, seed_path (if saved).
    """
    source = url or CSV_URL

    # Step 1: Download
    print(f"Downloading CSV from {source}...")
    csv_text = fetch_csv(source)
    print(f"Downloaded {len(csv_text)} bytes")

    # Step 2: Parse
    print("Parsing draws...")
    draws = parse_draws(csv_text)
    print(f"Parsed {len(draws)} draws")

    # Step 3: Store
    print("Storing in SQLite...")
    count = store_draws(draws, source_url=source)
    print(f"Stored {count} draws in {get_db_path()}")

    result: dict[str, Any] = {
        "draws_count": count,
        "provenance": {
            "source_url": source,
            "parser_version": PARSER_VERSION,
        },
    }

    # Step 4: Save seed
    if save_seed:
        seed_path = save_seed_csv(csv_text)
        result["seed_path"] = seed_path
        print(f"Seed CSV saved to {seed_path}")

    return result
