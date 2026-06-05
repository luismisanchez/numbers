# Research: Python ML Backend

## Data Source Analysis

### Google Sheets CSV (Current JS Engine Source)

The current JS engine fetches data from a public Google Sheets CSV:
`https://docs.google.com/spreadsheets/d/e/2PACX-1vTZzm-.../pub?output=csv`

**Format**: `FECHA,N1,N2,N3,N4,N5,N6,SUEÑO` with header row
**Order**: Most recent draw first
**Volume**: ~250 draws (as of April 2026)

The Next.js API route (`/api/history`) proxies this CSV server-side, caches
for 1 hour, and returns JSON with draws, frequencies, gaps, and dream stats.

**Decision**: The Python backend will download the same CSV directly, parse it,
and store the data in SQLite. The seed CSV can be committed to the repo.

### Existing JS Engine (euroDreamsEngine.ts)

The Frankenstein engine exposes:
- `scoreCombo(arr)` → score (0-42) — 9 rules with weights
- `generateFrankenstein(maxIterations, historical)` → number[6]
- `calculateStats(arr)` → EuroDreamsStats (detailed per-rule breakdown)
- `calculateNumberWeights(frequencies, totalDraws)` → weighted probabilities
- `generateDream(historical)` → dream number (1-5)

**Decision**: All these functions will be replicated in Python under
`eurodreams/engine/`, with identical logic to ensure SC-002 compatibility
(±1 point per bucket).

## Technology Choices

### Python Environment
- **Decision**: Use `uv` for environment and dependency management
- **Rationale**: Already available in the dev environment, faster than pip/venv
- **Alternatives considered**: pip + venv (slower, more verbose)

### SQLite
- **Decision**: Use Python stdlib `sqlite3`
- **Rationale**: Zero dependencies, sufficient for ~250 rows, portable
- **Alternatives considered**: DuckDB (overkill for this scale), PostgreSQL (would require server setup)

### CLI Framework
- **Decision**: Use Python stdlib `argparse`
- **Rationale**: Zero dependencies, sufficient for educational tool
- **Alternatives considered**: Click (cleaner but adds dependency), Typer (adds dependency)

### ML Library
- **Decision**: scikit-learn
- **Rationale**: Industry standard, matches Kaggle Intro to ML course (Random Forest)
- **Alternatives considered**: None — scikit-learn is the obvious choice

## Architecture Decisions

### Layered Package Structure
The package is organized as `eurodreams/` with four sub-packages:
- `data/` — data ingestion, SQLite storage, loading
- `engine/` — Frankenstein rules, scoring, generation
- `ml/` — ML model training, validation, persistence
- `cli/` — command-line interface

**Rationale**: Clear separation of concerns. The engine layer can be migrated
from JS one function at a time. When a future API layer (FastAPI) is added,
it imports directly from `eurodreams.*`.

### SQLite Schema
The `draws` table mirrors the existing API response format:
```sql
CREATE TABLE draws (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    draw_date TEXT NOT NULL,
    n1 INTEGER NOT NULL, n2 INTEGER NOT NULL,
    n3 INTEGER NOT NULL, n4 INTEGER NOT NULL,
    n5 INTEGER NOT NULL, n6 INTEGER NOT NULL,
    dream INTEGER NOT NULL,
    UNIQUE(draw_date)
);

CREATE TABLE provenance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_url TEXT NOT NULL,
    retrieved_at TEXT NOT NULL,
    parser_version TEXT NOT NULL,
    total_draws INTEGER NOT NULL
);
```
