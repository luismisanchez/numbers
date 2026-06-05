# Quickstart: Feature Importance Explorer

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Prerequisites

- FastAPI sidecar corriendo (`cd backend && uv run uvicorn api.main:app --port 8000`)
- Modelo cacheado (hacer GET /predict al menos una vez)

## Validation Scenarios

### Scenario 1: Endpoint devuelve importancias

```bash
curl http://localhost:8000/api/py/feature-importance | python3 -m json.tool
```

**Esperado**: JSON con array `features` ordenado por importancia descendente. Cada item tiene `name`, `importance`, `category`. `n_features` es 162 o 172.

### Scenario 2: Top-N configurable

```bash
curl "http://localhost:8000/api/py/feature-importance?top=5" | python3 -m json.tool
```

**Esperado**: Solo 5 features en el array.

### Scenario 3: Sin modelo cacheado

Hacer `GET /api/py/feature-importance` antes de entrenar el modelo por primera vez.

**Esperado**: Código 202 con `{"status": "training"}`.

### Scenario 4: Gráfico en el dashboard

Navegar a `http://localhost:3000/ml-dashboard`.

**Esperado**: Bajo las métricas walk-forward y la procedencia, se ven barras horizontales con las top 15 features, coloreadas por categoría.

## Contracts

Ver [contracts/api.md](contracts/api.md).

## Data Model

Ver [data-model.md](data-model.md).
