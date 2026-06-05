# API Contracts: ML Dashboard Redesign

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05

## No Changes

El rediseño visual del ML Dashboard **no introduce cambios en los contratos de la API**. Los 5 endpoints que consume el dashboard son los mismos que los definidos en la feature 006:

| Endpoint | Propósito | Sin cambios desde |
|----------|-----------|-------------------|
| `GET /api/py/predict` | Predicción ML | Feature 006 |
| `GET /api/py/training/status` | Polling cold start | Feature 006 |
| `GET /api/py/stats` | Estadísticas históricas | Feature 006 |
| `GET /api/py/provenance` | Procedencia de datos | Feature 006 |
| `GET /api/py/health` | Health check | Feature 006 |

Ver [contracts/api.md de la feature 006](../../006-frontend-dashboard/contracts/api.md) para la especificación completa de cada endpoint.
