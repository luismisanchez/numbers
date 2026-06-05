# API Contracts: Frankenstein ML Features

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05

## No Changes

Esta feature **no introduce cambios en los contratos de la API**. Los endpoints, tipos de respuesta y comportamiento del sidecar FastAPI son idénticos.

| Endpoint | ¿Cambia? | Motivo |
|----------|----------|--------|
| `GET /api/py/predict` | ❌ No | Solo cambia el modelo interno — la respuesta es la misma estructura |
| `GET /api/py/training/status` | ❌ No | Sin cambios |
| `GET /api/py/stats` | ❌ No | Sin cambios |
| `GET /api/py/provenance` | ❌ No | Sin cambios |
| `GET /api/py/health` | ❌ No | Sin cambios |

La única diferencia visible es que el modelo puede predecir con ligeramente más precisión (si las features mejoran el mean_hits), pero el formato de la respuesta es exactamente el mismo.
