# Quickstart: Python ML Backend

## Prerequisites

- `uv` installed (already available in the dev environment)
- Python 3.14 (managed by `uv` automatically)

## Setup

```bash
# Navigate to the backend directory
cd backend/

# Create virtual environment and install dependencies
uv sync

# Load historical data from Lotoideas
uv run eurodreams load
```

**Expected outcome**: The load command downloads the CSV, parses it, stores
in `data/eurodreams.db`, and prints:
```
Loaded 254 draws from Lotoideas
Provenance: source=lotoideas.com, retrieved=2026-06-05T12:00:00Z
```

## Validation

### 1. Basic Data Exploration

```bash
uv run eurodreams stats
```

**Expected outcome**: Shows total draws, date range, frequency table per
number (hot + cold), and dream frequency — matching the output of the
existing JS `analyze_history.js` script.

### 2. Rule Engine Validation

```bash
uv run eurodreams validate
```

**Expected outcome**: Runs all 9 rules against every historical draw, prints
score distribution, compares with JS baseline and reports PASS/FAIL for
each score bucket (±1 point tolerance per SC-002).

### 3. Score a Single Combination

```bash
uv run eurodreams score 1 8 15 22 30 37
```

**Expected outcome**: Prints total weighted score (0-42) and per-rule
breakdown matching `calculateStats()` from the JS engine.

### 4. Train and Evaluate an ML Model

```bash
uv run eurodreams train
```

**Expected outcome**: Trains a Random Forest on first 80% of draws
(chronological), evaluates on last 20%, prints:
```
Train size: 203 draws | Test size: 51 draws
MAE: 2.34
Distribution distance (KS): 0.12
```

### 5. Check Model Reliability Over Time

```bash
# After downloading new draws:
uv run eurodreams load
uv run eurodreams check-reliability
```

**Expected outcome**: Re-evaluates saved model against newest draws, shows
how MAE and distribution metrics change over time per SC-005.

## Architecture Overview

For details, see:
- [Data Model](data-model.md) — entity definitions and relationships
- [Contracts](contracts/) — CLI and library interface contracts
- [Plan](plan.md) — implementation overview
