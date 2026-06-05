# Data Model: Frankenstein ML Features

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Overview

Tres nuevas funciones/módulos que se integran en el pipeline de entrenamiento ML existente. No hay nuevas entidades de datos persistentes.

## Funciones

### frankenstein_features.py (NUEVO)

```python
def compute_frankenstein_features(numbers: list[int]) -> dict[str, float]:
    """Compute the 9 Frankenstein rule scores for a single draw.

    Args:
        numbers: Lista de 6 números + Número Sueño (7 elementos).

    Returns:
        Dict con claves: score_sum, score_parity, score_decades,
        score_endings, score_rows, score_columns, score_consecutiveness,
        score_gaps, score_neighbors, score_total
    """
```

**Dependencias**: `eurodreams.engine.generator.score_combo`
**Salida**: 10 valores float (9 reglas + total)

### train.py — _build_temporal_training_data() (MODIFICADO)

**Cambio**: Acepta nuevo parámetro `use_frankenstein: bool = True`.

Cuando `use_frankenstein=True`:
1. Para cada sorteo en el training set, llama a `compute_frankenstein_features()`
2. Añade los 10 valores al feature vector de ese sorteo
3. El feature vector pasa de ~165 a ~175 dimensiones

Cuando `use_frankenstein=False`:
- Comportamiento actual (sin cambios, para comparación)

### train.py — train_temporal_model() (MODIFICADO)

**Cambio**: Acepta nuevo parámetro `use_frankenstein: bool = True` que pasa a `_build_temporal_training_data()`.

### evaluate.py — run_comparison() (NUEVO or integrar en predict_combination)

```python
def run_comparison(df, n_jobs=4) -> ComparisonReport:
    """Train two models (with/without Frankenstein features) and compare."""

@dataclass
class ComparisonReport:
    with_frankenstein: WalkForwardReport
    without_frankenstein: WalkForwardReport
    winner: str  # "frankenstein" | "baseline" | "tie"
    mean_hits_diff: float
```

## Feature Vector Structure

### Actual (165 features)

```
[gaps_1..40, freq_recent_10_1..40, freq_recent_30_1..40, freq_all_1..40, autocorr, draw_idx]
  └─ 40 ──┘  └─── 40 ─────────┘  └─── 40 ─────────┘  └─ 40 ────┘  └── 2 ──┘
```

### Nuevo (~175 features)

```
[gaps_1..40, freq_recent_10_1..40, freq_recent_30_1..40, freq_all_1..40,
 autocorr, draw_idx,
 score_sum, score_parity, score_decades, score_endings, score_rows,
 score_columns, score_consecutiveness, score_gaps, score_neighbors, score_total]
                                                          └── 10 Frankenstein ──┘
```

## Data Flow

```mermaid
flowchart LR
    A[load_history] --> B[df_sorted]
    B --> C{use_frankenstein?}
    C -->|No| D[_build_features sin frankenstein]
    C -->|Sí| E[compute_frankenstein_features<br/>para cada sorteo]
    E --> F[_build_features con frankenstein]
    D --> G[Entrenar modelo A]
    F --> H[Entrenar modelo B]
    G --> I[walk_forward A]
    H --> J[walk_forward B]
    I --> K[Comparar mean_hits]
    J --> K
    K -->|A≥B| L[Usar modelo A<br/>sin frankenstein]
    K -->|B>A| M[Usar modelo B<br/>con frankenstein]
```

## Rule Scores Reference

| # | Regla | Peso | Feature key | Rango típico |
|---|-------|------|-------------|--------------|
| 1 | Suma | ×1 | score_sum | 0-2 |
| 2 | Paridad | ×2 | score_parity | 0-4 |
| 3 | Décadas | ×3 | score_decades | 0-6 |
| 4 | Terminaciones | ×3 | score_endings | 0-6 |
| 5 | Filas | ×3 | score_rows | 0-6 |
| 6 | Columnas | ×2 | score_columns | 0-4 |
| 7 | Consecutividad | ×2 | score_consecutiveness | 0-4 |
| 8 | Gaps | ×3 | score_gaps | 0-6 |
| 9 | Vecinos | ×2 | score_neighbors | 0-4 |
| - | **Total** | - | score_total | 0-42 |
