# Data Model: Python ML Backend

## Core Entities

### HistoricalDraw
Represents a single EuroDreams lottery draw.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | INTEGER | PK, AUTOINCREMENT | Unique identifier |
| `draw_date` | TEXT | NOT NULL, UNIQUE, format DD/MM/YYYY | Date of the draw |
| `n1` | INTEGER | NOT NULL, 1-40 | First drawn number (sorted ascending) |
| `n2` | INTEGER | NOT NULL, 1-40 | Second drawn number |
| `n3` | INTEGER | NOT NULL, 1-40 | Third drawn number |
| `n4` | INTEGER | NOT NULL, 1-40 | Fourth drawn number |
| `n5` | INTEGER | NOT NULL, 1-40 | Fifth drawn number |
| `n6` | INTEGER | NOT NULL, 1-40 | Sixth drawn number |
| `dream` | INTEGER | NOT NULL, 1-5 | Dream number (sueño) |

**Identity**: `draw_date` is unique — each date has exactly one draw.

**Validation**:
- Numbers 1-6 must be strictly ascending: `n1 < n2 < n3 < n4 < n5 < n6`
- All numbers in range [1, 40]
- Dream in range [1, 5]

### ProvenanceRecord
Tracks the source and freshness of ingested data.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | INTEGER | PK, AUTOINCREMENT | Unique identifier |
| `source_url` | TEXT | NOT NULL | URL from which data was downloaded |
| `retrieved_at` | TEXT | NOT NULL, ISO 8601 | Timestamp of data retrieval |
| `parser_version` | TEXT | NOT NULL | Version identifier of the parsing code |
| `total_draws` | INTEGER | NOT NULL | Number of draws ingested in this batch |

### CombinationScore
Result of scoring a 6-number combination against the 9 Frankenstein rules.

| Field | Type | Range | Description |
|-------|------|-------|-------------|
| `combination` | number[6] | 1-40 | The 6 numbers being scored |
| `total_score` | INTEGER | 0-42 | Weighted total across all 9 rules |
| `rules` | RuleScore[9] | — | Per-rule breakdown |

### RuleScore
Score for a single Frankenstein rule.

| Field | Type | Description |
|-------|------|-------------|
| `points` | 0 \| 1 \| 2 | Base points (0 = fail, 1 = acceptable, 2 = ideal) |
| `weight` | 1 \| 2 \| 3 | Historical frequency weight (×1, ×2, ×3) |
| `weighted` | INTEGER | `points × weight` |

### ModelEvaluationReport
Result of evaluating a trained ML model against a test set.

| Field | Type | Description |
|-------|------|-------------|
| `train_size` | INTEGER | Number of draws used for training |
| `test_size` | INTEGER | Number of draws used for evaluation |
| `split_date` | TEXT | Temporal split boundary date |
| `mae` | FLOAT | Mean Absolute Error on test set |
| `dist_distance` | FLOAT | Distribution distance (histogram overlap or KS) |
| `score_distribution` | dict | Histogram of predicted scores vs actual |
| `baseline_comparison` | dict | Metrics compared against current engine version |

## State Transitions

### Data Ingestion Flow
```
[Lotoideas CSV] → [raw CSV string] → [parse & validate] → [SQLite INSERT/UPDATE]
       ↑                         ↑                           ↑
  fetch_csv()             parse_draws()              store_draws()
```

### ML Model Lifecycle
```
[SQLite data] → [train_test_split()] → [model.fit(train)] → [evaluate(test)]
                                                            ↕
                                                  [persistence.save() / load()]
```

## Relationships

```
HistoricalDraw 1──N RuleScore      (one draw has 9 rule scores)
RuleScore N────1 RuleConfig        (each score references a rule definition)
HistoricalDraw N──1 Provenance     (many draws come from one ingestion batch)
```
