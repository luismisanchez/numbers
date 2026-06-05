# API Contracts: Feature Importance Explorer

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05

## Endpoint

### `GET /api/py/feature-importance`

Obtiene las importancias de features del modelo temporal cacheado.

**Response 200 (modelo cacheado):**

```json
{
  "features": [
    {"name": "gap_01", "importance": 0.0342, "category": "gaps"},
    {"name": "freq10_15", "importance": 0.0281, "category": "frecuencias"},
    {"name": "freq_all_22", "importance": 0.0275, "category": "frecuencias"},
    {"name": "gap_15", "importance": 0.0268, "category": "gaps"}
  ],
  "n_features": 172,
  "model_type": "baseline",
  "n_estimators": 40
}
```

**Response 202 (modelo no cacheado):**

```json
{
  "status": "training",
  "detail": "Model is training"
}
```

### Query Parameters

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| top | int | 15 | Número de features a devolver (usa 0 para todas) |

### Categorías de Features

| Categoría | Prefijos | Color |
|-----------|----------|-------|
| gaps | gap_ | #60a5fa |
| frecuencias | freq10_, freq30_, freq_all_ | #34d399 |
| meta | autocorr, draw_idx | #fbbf24 |
| frankenstein | score_ | #f472b6 |
