# Implementation Plan: Python ML Backend

**Branch**: `003-python-ml-backend` | **Date**: 2026-06-05 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/003-python-ml-backend/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Create a Python library/CLI backend that loads historical EuroDreams draw data
into a SQLite database, reproduces the 9 Frankenstein rules in Python, and
provides a foundation for ML exercises (Random Forest, train/test split, MAE
validation). Designed with layered architecture (data/engine/cli) for future
migration of the JS engine to Python.

## Technical Context

**Language/Version**: Python 3.14 (via `uv`, already available in the environment)  
**Primary Dependencies**: Pandas, NumPy, SciPy, scikit-learn  
**Storage**: SQLite (stdlib `sqlite3`) with seed CSV committed to repo  
**Testing**: pytest (via `uv run pytest`)  
**Target Platform**: Linux (current dev environment)  
**Project Type**: Python package with CLI (library + CLI commands)  
**Performance Goals**: Educational — no strict latency targets. ~250 draws, rule evaluation expected < 1s. Data ingestion < 10s.  
**Constraints**: Managed via `uv`; standalone from Next.js frontend; all code committed to repo; no Jupyter notebooks.  
**Scale/Scope**: Single user, educational tool, ~250 historical draws.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **Statistical Foundation**: The Python backend reproduces the same statistical
  rules (LLN, CLT, Regression to the Mean) already established in the JS engine.
  No new statistical claims are made. (Principle I)
- [x] **Historical Alignment**: All 9 Frankenstein rules and their weights (×3/×2/×1)
  are replicated directly from the JS engine's empirically calibrated values.
  (Principle II)
- [x] **Overfitting Prevention**: ML exercises use proper train/test splits and
  explicit validation metrics. The spec requires simpler models unless generalization
  improvement is demonstrated. (Principle III)
- [x] **Responsible Disclosure**: Not applicable to this feature — no user-facing
  component is created. The existing frontend disclaimer remains unchanged.
  (Principle IV)
- [x] **Formal Validation**: Plan includes train/test (80/20 temporal), MAE distribution
  distance, and SC-002 baseline comparison against JS engine output. (Principle V)
- [x] **Data Integrity**: FR-002 mandates provenance records (source URL, retrieval
  timestamp, parser version). FR-003 requires column type validation. Seed data
  committed to repo for reproducibility. (Principle VI)

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
backend/
├── pyproject.toml          # Project metadata & dependencies (uv)
├── README.md               # Quickstart guide
├── eurodreams/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── loader.py       # SQLite → DataFrame, data validation
│   │   ├── ingestion.py    # Download CSV from Lotoideas, update SQLite
│   │   └── schema.py       # SQLite schema definitions
│   ├── engine/
│   │   ├── __init__.py
│   │   ├── rules.py        # 9 Frankenstein rules scoring
│   │   ├── generator.py    # generateFrankenstein(), scoreCombo(), etc.
│   │   └── weights.py      # calculateNumberWeights(), weighted random
│   ├── ml/
│   │   ├── __init__.py
│   │   ├── train.py        # Model training with train/test split
│   │   ├── evaluate.py     # MAE, distribution distance, metrics
│   │   └── persistence.py  # Save/load trained models
│   └── cli/
│       ├── __init__.py
│       └── commands.py     # CLI entry points (click or argparse)
│
tests/
├── test_loader.py
├── test_rules.py
├── test_engine.py
└── test_ml.py

data/
└── eurodreams.db           # SQLite database (gitignored after seed)
└── seed/                   # Seed CSV committed to repo
    └── historical.csv
```

**Structure Decision**: Layered Python package under `backend/` with clear
separation: `data/` (ingestion + storage), `engine/` (Frankenstein rules),
`ml/` (ML exercises), `cli/` (command-line interface). This mirrors the
spec's requirement for extensibility toward future migration.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
