# EuroDreams Python ML Backend

Python library and CLI for EuroDreams statistical analysis, rule-based generation, and ML exercises.

## Quickstart

```bash
cd backend/
uv run eurodreams load     # Download historical data
uv run eurodreams stats    # Show summary statistics
uv run eurodreams score 1 8 15 22 30 37  # Score a combination
uv run eurodreams validate # Validate against historical draws
uv run eurodreams train    # Train a Random Forest model
```

## Architecture

```
backend/
└── eurodreams/
    ├── data/         # CSV download, SQLite storage, DataFrame loader
    ├── engine/       # 9 Frankenstein rules, scoring, generation
    ├── ml/           # ML model training, evaluation, persistence
    └── cli/          # Argparse command-line interface
```

### Layers

- **data**: Downloads CSV from Lotoideas Google Sheets, parses into structured draws, stores in SQLite with provenance tracking. Provides `load_history()` → pandas DataFrame with ascending-order validation.
- **engine**: Replicates the 9 Frankenstein rules from the JS engine with identical logic:
  Sum, Parity, Decades, Consecutiveness, Endings, Columns, Rows, Gaps, Neighbors.
  Weights (×1/×2/×3) based on historical compliance frequency. Max score: 42.
- **ml**: Trains sklearn Random Forest on temporal train/test split (80/20 by chronology).
  Reports MAE and Kolmogorov-Smirnov distribution distance.
- **cli**: 6 commands via `uv run eurodreams <command>`

## Tech Stack

- **Python** 3.14 (via `uv`)
- **pandas**, **numpy**, **scipy**, **scikit-learn**
- **SQLite** (stdlib `sqlite3`)

## Validation

```bash
uv run eurodreams validate    # Score distribution over 270 historical draws
uv run eurodreams train       # MAE: ~2.5, KS distance: ~0.17
```

For full details, see `specs/003-python-ml-backend/`.
