# Quickstart: Frankenstein ML Features

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Prerequisites

- Python 3.14 + uv
- Backend dependencies instaladas (fastapi, uvicorn, scikit-learn, etc.)
- Sorteos históricos cargados (`uv run eurodreams load`)

## Validation Scenarios

### Scenario 1: Computar features Frankenstein para un sorteo

```bash
cd backend
uv run python3 -c "
from eurodreams.ml.frankenstein_features import compute_frankenstein_features
scores = compute_frankenstein_features([1, 8, 15, 22, 30, 37, 3])
print(scores)
"
```

**Esperado**: Diccionario con 10 scores (9 reglas + total). El score_total debe estar entre 0 y 42.

### Scenario 2: Entrenar modelo CON features Frankenstein

Forzar un reentrenamiento desde el ML Dashboard (botón "Reentrenar") o reiniciando FastAPI y llamando a GET /predict.

**Esperado**: El modelo se entrena con ~174 features. El tiempo de entrenamiento es similar al anterior (~90s).

### Scenario 3: Comparación con/sin features

```bash
cd backend
uv run python3 -c "
from eurodreams.ml.evaluate import run_comparison
from eurodreams.data.loader import load_history
import pandas as pd

df = load_history()
df_sorted = df.sort_values('draw_date').reset_index(drop=True)
report = run_comparison(df_sorted)
print('Ganador:', report.winner)
print('Diferencia mean_hits:', report.mean_hits_diff)
"
```

**Esperado**: El report muestra qué modelo ganó y la diferencia en mean_hits.

### Scenario 4: Verificar que la API sigue funcionando

```bash
curl http://localhost:8000/api/py/health
curl http://localhost:8000/api/py/predict?method=temporal
```

**Esperado**: Mismas respuestas que antes (misma estructura JSON).

## Contracts

Ver [contracts/api.md](contracts/api.md) — sin cambios.

## Data Model

Ver [data-model.md](data-model.md) para el detalle de features y funciones.
