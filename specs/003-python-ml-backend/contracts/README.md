# Contracts: Python ML Backend

## CLI Command Interface

The backend provides a CLI via `uv run eurodreams <command> [args]`.

### eurodreams load
Downloads and stores historical data.

```bash
uv run eurodreams load
```

**Expected outcome**: Downloads the latest CSV from Lotoideas, parses into
SQLite, prints count of ingested draws and provenance record.

### eurodreams stats
Shows summary statistics of stored data.

```bash
uv run eurodreams stats
```

**Expected outcome**: Prints total draws, date range, frequency table per
number (top 10 hot + top 10 cold), dream frequency.

### eurodreams score <n1> <n2> <n3> <n4> <n5> <n6>
Scores a given combination against the 9 Frankenstein rules.

```bash
uv run eurodreams score 1 8 15 22 30 37
```

**Expected outcome**: Prints total weighted score (0-42) and per-rule breakdown
with points, weight, and weighted score.

### eurodreams validate
Validates the Python rule engine against the JS baseline.

```bash
uv run eurodreams validate
```

**Expected outcome**: Scores all historical draws, prints score distribution,
compares with stored JS baseline (±1 per bucket), reports PASS/FAIL.

### eurodreams train
Trains a Random Forest model on historical patterns.

```bash
uv run eurodreams train [--test-size 0.2]
```

**Expected outcome**: Trains model on train split, evaluates on test split,
prints MAE, distribution distance, and score histogram comparison.

### eurodreams check-reliability
Re-evaluates a previously trained model against new draws.

```bash
uv run eurodreams check-reliability [--model <path>] [--last-n 10]
```

**Expected outcome**: Loads the saved model, fetches latest draws, compares
predictions vs actual outcomes for the last N draws, shows how MAE and
distribution evolve over time.

## Python Library Interface

### eurodreams.data.loader

```python
def load_history() -> pd.DataFrame:
    """Load all historical draws from SQLite into a DataFrame.
    Returns columns: draw_date, n1..n6, dream
    Raises DataError if database missing or corrupted.
    """

def summary_statistics(df: pd.DataFrame) -> dict:
    """Compute basic stats: total_draws, date_range, frequencies."""
```

### eurodreams.engine.rules

```python
def score_combo(numbers: list[int]) -> int:
    """Evaluate all 9 rules, return weighted total (0-42)."""

def calculate_stats(numbers: list[int]) -> EuroDreamsStats:
    """Return detailed per-rule breakdown (like JS calculateStats())."""
```

### eurodreams.engine.generator

```python
def generate_frankenstein(
    max_iterations: int = 50_000,
    frequencies: dict[int, int] | None = None,
    total_draws: int | None = None,
) -> list[int]:
    """Generate a 6-number combination in the realistic zone [25-35]."""
```

### eurodreams.ml.train

```python
def train_test_split_temporal(
    df: pd.DataFrame, test_size: float = 0.2
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split by chronological order, train=earliest 80%, test=latest 20%."""

def train_model(
    train_df: pd.DataFrame, model_type: str = "random_forest"
):
    """Train sklearn model on historical patterns."""
```

### eurodreams.ml.evaluate

```python
def calculate_mae(y_true: list[float], y_pred: list[float]) -> float:
    """Mean Absolute Error."""

def distribution_distance(
    y_true: list[float], y_pred: list[float]
) -> float:
    """Kolmogorov-Smirnov or histogram overlap distance."""
```

## SQLite Schema Contract

```sql
CREATE TABLE IF NOT EXISTS draws (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    draw_date TEXT NOT NULL UNIQUE,
    n1 INTEGER NOT NULL CHECK(n1 >= 1 AND n1 <= 40),
    n2 INTEGER NOT NULL CHECK(n2 >= 1 AND n2 <= 40),
    n3 INTEGER NOT NULL CHECK(n3 >= 1 AND n3 <= 40),
    n4 INTEGER NOT NULL CHECK(n4 >= 1 AND n4 <= 40),
    n5 INTEGER NOT NULL CHECK(n5 >= 1 AND n5 <= 40),
    n6 INTEGER NOT NULL CHECK(n6 >= 1 AND n6 <= 40),
    dream INTEGER NOT NULL CHECK(dream >= 1 AND dream <= 5),
    CHECK(n1 < n2 AND n2 < n3 AND n3 < n4 AND n4 < n5 AND n5 < n6)
);

CREATE TABLE IF NOT EXISTS provenance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_url TEXT NOT NULL,
    retrieved_at TEXT NOT NULL,
    parser_version TEXT NOT NULL,
    total_draws INTEGER NOT NULL
);
```
