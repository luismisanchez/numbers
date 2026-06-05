---

description: "Task list for Python ML Backend feature implementation"

---

# Tasks: Python ML Backend

**Input**: Design documents from `/specs/003-python-ml-backend/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Python backend lives under `backend/` at repository root
- Library package: `backend/eurodreams/`
- Tests: `backend/tests/`
- Data & seed files: `backend/data/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create backend directory structure and pyproject.toml with uv in backend/
- [X] T002 [P] Install dependencies (pandas, numpy, scipy, scikit-learn) via uv sync
- [X] T003 [P] Create tests directory structure in backend/tests/ with __init__.py
- [X] T004 Create SQLite schema (draws + provenance tables) in backend/eurodreams/data/schema.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Implement CSV download + parse logic in backend/eurodreams/data/ingestion.py (fetch from Google Sheets CSV — URL from historyService.ts, parse to HistoricalDraw objects)
- [X] T006 Implement SQLite store logic in backend/eurodreams/data/ingestion.py (INSERT/UPDATE draws, record provenance with source URL + timestamp)
- [X] T007 Implement data loader (SQLite → DataFrame) in backend/eurodreams/data/loader.py (load_history(), summary_statistics()). Include validation: numbers must be strictly ascending (n1 < n2 < ... < n6), all in [1-40], dream in [1-5]
- [X] T008 Download seed CSV from the Google Sheets URL and commit to backend/data/seed/historical.csv for first-time setup

**Checkpoint**: Foundation ready — user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Access Historical Data for Analysis (Priority: P1) 🎯 MVP

**Goal**: User can load historical EuroDreams draw data from Python and explore it with Pandas

**Independent Test**: Run `uv run eurodreams stats` — outputs total draws, date range, frequency table

### Implementation for User Story 1

- [X] T009 [P] [US1] Implement CLI framework (argparse) and `load` command in backend/eurodreams/cli/commands.py
- [X] T010 [P] [US1] Implement `stats` CLI command that calls loader + prints summary in backend/eurodreams/cli/commands.py
- [X] T011 [US1] Wire ingestion to CLI: `load` command → download → parse → store → print provenance

**Checkpoint**: User Story 1 complete — `uv run eurodreams load` downloads data, `uv run eurodreams stats` shows analysis

---

## Phase 4: User Story 2 - Reproduce Existing Rule Validation in Python (Priority: P2)

**Goal**: User can evaluate the 9 Frankenstein rules in Python and compare with the JS baseline

**Independent Test**: Run `uv run eurodreams validate` — score distribution matches JS baseline within ±1 per bucket

### Implementation for User Story 2

- [X] T012 [P] [US2] Implement areNeighbors() and countNeighborPairs() grid utilities in backend/eurodreams/engine/rules.py
- [X] T013 [P] [US2] Implement 9 rule evaluation functions (sum, parity, decades, consecutiveness, endings, columns, rows, gaps, neighbors) in backend/eurodreams/engine/rules.py
- [X] T014 [P] [US2] Implement scoreCombo() and calculateStats() in backend/eurodreams/engine/generator.py
- [X] T015 [P] [US2] Implement calculateNumberWeights() and weightedRandomNumber() in backend/eurodreams/engine/weights.py
- [X] T016 [P] [US2] Implement generateDream() in backend/eurodreams/engine/generator.py
- [X] T017 [P] [US2] Implement generateFrankenstein() (generate 6-number combo in realistic zone [25-35]) in backend/eurodreams/engine/generator.py
- [X] T018 [US2] Implement `score` CLI command (score a single combination) in backend/eurodreams/cli/commands.py
- [X] T019 [US2] Implement `validate` CLI command (score all draws, compare with JS) in backend/eurodreams/cli/commands.py
- [X] T020 [US2] Run validation against JS baseline, verify SC-002 (±1 per bucket)

**Checkpoint**: User Story 2 complete — `uv run eurodreams score 1 8 15 22 30 37` outputs per-rule breakdown, `uv run eurodreams validate` confirms alignment with JS engine

---

## Phase 5: User Story 3 - Train and Evaluate a Simple ML Model (Priority: P3)

**Goal**: User can train a Random Forest model on historical patterns and evaluate with proper ML validation

**Independent Test**: Run `uv run eurodreams train` — outputs MAE and distribution distance on a temporal test split

### Implementation for User Story 3

- [X] T021 [P] [US3] Implement train_test_split_temporal() in backend/eurodreams/ml/train.py
- [X] T022 [P] [US3] Implement calculate_hits() in backend/eurodreams/engine/generator.py
- [X] T023 [P] [US3] Implement MAE and distribution distance (KS) in backend/eurodreams/ml/evaluate.py
- [X] T024 [P] [US3] Implement model persistence (save/load with pickle) in backend/eurodreams/ml/persistence.py
- [X] T025 [US3] Implement `train` CLI command in backend/eurodreams/cli/commands.py
- [X] T026 [US3] Implement `check-reliability` CLI command in backend/eurodreams/cli/commands.py

**Checkpoint**: User Story 3 complete — `uv run eurodreams train` trains and evaluates, `uv run eurodreams check-reliability` compares model against new draws

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, packaging, and final validation

- [X] T027 [P] Create backend/README.md with quickstart and architecture overview
- [X] T028 [P] Ensure backend/data/seed/historical.csv is committed to repo
- [X] T029 Run full validation: load → stats → validate → train → check-reliability
- [X] T030 Add .gitignore entry for backend/data/eurodreams.db (ignore DB, keep seed CSV)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) — No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) — No dependencies on US1
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) — Depends on engine (US2) for generateFrankenstein() and scoring

### Within Each User Story

- Models and utilities before services
- Services before CLI commands
- Story complete before moving to next priority

### Parallel Opportunities

- T002 (deps), T003 (tests dir), and T004 (schema) — can run in parallel
- T009 (CLI framework) and T010 (stats command) — can run in parallel
- T012-T017 (engine subsystem) — all [P] can run in parallel (different files)
- T021-T024 (ML subsystem) — all [P] can run in parallel (different files)

---

## Parallel Example: User Story 2

```bash
# Launch all engine components together:
Task: "Implement areNeighbors() and countNeighborPairs() in backend/eurodreams/engine/rules.py"
Task: "Implement 9 rule evaluation functions in backend/eurodreams/engine/rules.py"
Task: "Implement scoreCombo() and calculateStats() in backend/eurodreams/engine/generator.py"
Task: "Implement calculateNumberWeights() in backend/eurodreams/engine/weights.py"
Task: "Implement generateFrankenstein() in backend/eurodreams/engine/generator.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1 — `load` + `stats` commands
4. **STOP and VALIDATE**: Test data loading and statistics independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (data loading) → Test independently → P1 done
3. Add User Story 2 (rule engine) → Test independently → P2 done
4. Add User Story 3 (ML model) → Test independently → P3 done
5. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
