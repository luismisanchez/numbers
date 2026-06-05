# Feature Specification: Python ML Backend

**Feature Branch**: `003-python-ml-backend`  
**Created**: 2026-06-05  
**Status**: Draft  
**Input**: User description: "añade backend simple en python para realizar mas adelante ejercicios de machine learning"

## Clarifications

### Session 2026-06-05

- Q: How does the Python backend acquire historical draw data? → A: Download CSV/JSON from Lotoideas into a local SQLite database; refresh periodically after each new draw; enables model validation against real new results over time.
- Q: How should the package validate model reliability against new draws? → A: Incremental CLI `check-reliability` command (Option C). Additionally, the backend must be designed as an extensible Python library with layered architecture (data/engine/api) to support progressive migration of the Frankenstein engine from JS and eventual FastAPI serving to the frontend.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Access Historical Data for Analysis (Priority: P1)

As a data science learner, I want to load historical EuroDreams draw data from
Python so I can practice data exploration techniques (Pandas groupby, summary
functions, filtering), just like I learned in the Kaggle Pandas course.

**Why this priority**: Without data access, no ML exercises are possible. This
is the foundation for everything else.

**Independent Test**: User can run a Python script that loads all historical
draws and outputs basic summary statistics (total draws, date range, frequency
per number) without errors.

**Acceptance Scenarios**:

1. **Given** a fresh Python environment, **When** the user imports the data
   module and calls `load_history()`, **Then** a DataFrame with all historical
   draws is returned with correct column types and no missing values.
2. **Given** loaded historical data, **When** the user calls
   `summary_statistics()`, **Then** the output includes total draws, number
   frequency table, and date range.

---

### User Story 2 - Reproduce Existing Rule Validation in Python (Priority: P2)

As a data science learner, I want to reproduce the 9 Frankenstein rules in
Python so I can compare results with the existing JS `analyze_history.js`
and practice implementing algorithmic logic in Python.

**Why this priority**: Reproducing existing logic validates the Python
implementation and provides a familiar bridge between the current project
and the new ML exercises.

**Independent Test**: User can run a Python script that evaluates all 9 rules
against the historical data and produces a score distribution that matches
the output of `analyze_history.js` within a small tolerance.

**Acceptance Scenarios**:

1. **Given** historical draw data loaded in Python, **When** the user runs
   `evaluate_draw(draw)` for each historical draw, **Then** the resulting
   score distribution has the same shape and summary statistics as the JS
   reference output.
2. **Given** the Python rule engine, **When** the user computes rule-level
   statistics, **Then** each rule's historical compliance rate matches the
   JS baseline (e.g., Rule 1 endings ~97%, Rule 3 decades ~90%).

---

### User Story 3 - Train and Evaluate a Simple ML Model (Priority: P3)

As an ML learner, I want to train simple models (like Random Forest from
the Kaggle Intro to ML course) on historical patterns and evaluate their
performance using proper validation metrics (MAE, train/test split) so I
can practice the full ML workflow.

**Why this priority**: This is the ultimate goal — applying ML concepts from
the courses to a real dataset with proper validation discipline.

**Independent Test**: User can train a model on the first 80% of historical
draws (chronological), predict on the last 20%, and compute MAE between
predicted and actual score distributions.

**Acceptance Scenarios**:

1. **Given** a train/test split of historical data, **When** the user trains
   a model and evaluates it, **Then** the evaluation outputs include MAE,
   distribution distance (Kolmogorov-Smirnov), and score histogram comparison
   between predicted and actual.
2. **Given** a trained model, **When** the user generates new combinations,
   **Then** the output combination falls within the realistic zone (25-35/42
   points) and follows the constitution's overfitting prevention guidelines.

---

### Edge Cases

- What happens when the remote data source (Lotoideas) is unavailable?
- How does the system handle a dataset with fewer draws than needed for a
  meaningful train/test split (e.g., < 20 draws)?
- How does the system behave when data parsing produces unexpected formats
  (missing columns, malformed dates, non-numeric values)?
- What happens if the SQLite database is missing or corrupted on first run?
- How does the ingestion script handle duplicate draws (re-downloading the
  same draw that already exists in the database)?
- How does the system behave when a new draw is added mid-analysis session?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a Python package (or module) that can load
  historical EuroDreams draw data from a local SQLite database into a
  structured, typed representation (Pandas DataFrame or equivalent).
- **FR-002**: System MUST include a data ingestion script that downloads the
  latest draws from the Lotoideas source and stores them in the SQLite
  database, preserving provenance (source URL, retrieval timestamp, parser
  version) per the constitution's Principle VI.
- **FR-003**: Data loading MUST validate column types and raise clear errors
  if data types don't match expectations (Principle VI).
- **FR-004**: System MUST implement all 9 Frankenstein rules (terminations,
  rows, decades, gaps, consecutivity, parity, columns, grid neighbours, sum)
  in Python, with per-rule scoring and configurable weights.
- **FR-005**: System MUST support a train/test temporal split function
  (default 80/20) that respects chronological order (Principle V - Formal
  Validation).
- **FR-006**: System MUST compute MAE and distribution distance (histogram
  overlap or Kolmogorov-Smirnov) when comparing generated vs. historical
  distributions (Principle V).
- **FR-007**: System MUST provide a CLI entry point with at least the following
  commands: data loading, rule evaluation, validation pipeline, and
  `check-reliability` (compare last N new draws against model predictions)
  without requiring a Python IDE or notebook.
- **FR-008 (Constitution)**: All validation scripts and analysis pipelines
  MUST be committed to the repository for reproducibility (Principle VI +
  Quality Gates).
- **FR-009 (Constitution)**: Any ML model or generation logic MUST avoid
  overfitting — prefer simpler models unless evidence of improved
  generalization is provided (Principle III).

### Key Entities *(include if feature involves data)*

- **Historical Draw**: A single EuroDreams lottery draw with draw date,
  6 main numbers (1-40), 1 dream number (1-5), and score breakdown.
- **Rule Configuration**: Definition of one of the 9 Frankenstein rules —
  name, weight factor (x3/x2/x1), evaluation function, ideal and acceptable
  thresholds.
- **Model Evaluation Report**: Output object containing train/test split
  parameters, MAE, distribution distance, score histogram comparison, and
  baseline comparison status.
- **Provenance Record**: Documented source URL, retrieval timestamp, parsing
  version, and data schema for any loaded dataset.
- **Draw Database**: Local SQLite database containing all historical draws
  with provenance metadata per draw; supports incremental updates as new
  draws are published.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A data science learner can install dependencies, load historical
  data, and compute basic statistics in under 5 minutes following quickstart
  documentation.
- **SC-002**: The Python rule engine produces a score distribution that matches
  the JS baseline (`analyze_history.js`) within ±1 point per score bucket for
  the same historical dataset.
- **SC-003**: An ML model trained on historical data can be evaluated with
  a train/test split and produce MAE + distribution distance metrics in a
  single CLI command.
- **SC-004**: All Python code and validation scripts are committed to the
  repository and runnable without manual data downloads.
- **SC-005**: A user can run the ingestion script to download new draws and
  immediately re-evaluate a previously trained model against the new data,
  observing how model accuracy changes over time.

## Assumptions

- The Python environment uses standard data science packages: Pandas, NumPy,
  SciPy, scikit-learn.
- The package is standalone from the Next.js frontend — no shared runtime or
  API coupling. The existing JS engine remains the source of truth for the
  interactive dashboard.
- Historical draw data is stored in a local SQLite database. An ingestion
  script downloads the latest results from Lotoideas and updates the database
  incrementally (new draws only). The seed dataset can be committed to the
  repo for first-time setup, then refreshed on demand.
- Jupyter notebooks are **out of scope** for this feature — exercises will
  be done via Python scripts and CLI commands.
- The ML models are experimental/educational — production-grade accuracy is
  not expected given the random nature of lottery draws.
- The feature directory will follow the project's Python conventions and
  use `uv` for package management (already available in the environment).
- The Python package is structured with clear separation of concerns (data
  ingestion, engine logic, CLI) to support progressive migration of the
  Frankenstein engine from JS and eventual FastAPI serving to the frontend.
  This migration is explicitly **out of scope** for this feature.
