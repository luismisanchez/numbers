# EuroDreams Python ML Backend

Python library and CLI for EuroDreams statistical analysis, rule-based generation, and ML exercises.

## Quickstart

```bash
cd backend/
uv run eurodreams load     # Download historical data
uv run eurodreams stats    # Show summary statistics
uv run eurodreams score 1 8 15 22 30 37  # Score a combination
uv run eurodreams validate # Validate against historical draws
uv run eurodreams train    # Train a Frankenstein score predictor

# NEW: Temporal ML Prediction
uv run eurodreams predict --method temporal    # ML-based next-draw prediction
uv run eurodreams predict --method engine      # Frankenstein engine prediction
uv run eurodreams predict --compare            # Compare both methods
uv run eurodreams predict --method temporal --top 5  # Top 5 alternatives
```

## FastAPI Sidecar API

The project includes a **FastAPI sidecar** server that exposes ML predictions, statistics, and data provenance as REST endpoints for the Next.js frontend.

### Architecture

```
[Browser] → Next.js (port 3000)
                ↓ rewrite /api/py/*
          FastAPI (port 8000, loopback)
                ↓
          Python ML modules + SQLite
```

Next.js rewrites `/api/py/*` → `http://127.0.0.1:8000/api/py/*`, making all API calls same-origin.

### Running the server

```bash
cd backend/
uv run uvicorn api.main:app --reload --port 8000
```

### Available endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/py/health` | GET | Server health, model cache status, draw count |
| `/api/py/predict?method=temporal` | GET | ML prediction (returns 202 on cold start, poll `Location` header) |
| `/api/py/predict?method=engine` | GET | Frankenstein engine prediction |
| `/api/py/training/status` | GET | Poll training progress (for async model training) |
| `/api/py/stats` | GET | Historical statistics (hot/cold numbers, dream frequencies) |
| `/api/py/provenance` | GET | Data source provenance (URL, retrieval timestamp, parser version) |

### Predict flow (cold start)

1. First `/api/py/predict` returns **202 Accepted** with `Location: /api/py/training/status`
2. Client polls `/api/py/training/status` until `status: "complete"`
3. Retry `/api/py/predict` — returns **200 OK** with prediction data
4. Subsequent predicts are instantaneous (model stays cached)

### Type safety

Generate TypeScript types from the OpenAPI schema:

```bash
npx openapi-typescript http://localhost:8000/openapi.json -o types/api.ts
```

### Running both servers

```bash
# Terminal 1: FastAPI
cd backend && uv run uvicorn api.main:app --reload --port 8000

# Terminal 2: Next.js
cd .. && npm run dev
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
  **NEW: `predict.py`** — MultiOutputClassifier para predicción del próximo sorteo con walk-forward validation.
- **cli**: 7 comandos via `uv run eurodreams <command>`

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
