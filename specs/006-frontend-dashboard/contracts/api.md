# API Contracts: Frontend ML Dashboard

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Overview

El dashboard frontend consume 5 endpoints del backend FastAPI sidecar. Todos los endpoints están bajo `/api/py/` y son redirigidos por el rewrite de `next.config.ts` a `http://127.0.0.1:8000/api/py/`.

**Base URL**: `/api/py` (local) → `http://127.0.0.1:8000/api/py` (FastAPI)
**Content-Type**: `application/json`
**Auth**: None

---

## GET /api/py/health

**Propósito**: Verificar que el servidor está vivo y saber si el modelo está cacheado.

**Response 200**:

```json
{
  "status": "healthy",
  "model_cached": true,
  "draws": 270,
  "training_status": "idle"
}
```

| Campo | Tipo | Descripción |
|-------|------|-------------|
| status | string | Siempre "healthy" |
| model_cached | boolean | true si el modelo temporal está en memoria |
| draws | number | Número de sorteos en la base de datos |
| training_status | string | "idle" \| "training" \| "complete" \| "error" |

---

## GET /api/py/predict

**Propósito**: Obtener la predicción del próximo sorteo.

**Query params**:
| Param | Default | Descripción |
|-------|---------|-------------|
| method | "temporal" | "temporal" (ML) o "engine" (Frankenstein) |
| top | 1 | Número de combinaciones alternativas |

**Response 200** (modelo cacheado):

```json
{
  "prediction": [
    {
      "numbers": [10, 16, 17, 23, 26, 35],
      "confidence": [0.3348, 0.5202, 0.4627, 0.4285, 0.3933, 0.3385]
    }
  ],
  "dream": { "number": 1, "confidence": 0.2259 },
  "report": {
    "mean_hits": 0.9318,
    "std_hits": 0.8366,
    "baseline_mean_hits": 0.9455,
    "improvement": -0.0136,
    "mae": 11.1227,
    "dist_distance": 0.5,
    "n_draws": 220
  },
  "provenance": {
    "source_url": "https://docs.google.com/...",
    "retrieved_at": "2026-06-05T15:24:49Z",
    "parser_version": "0.1.0"
  },
  "disclaimer": "Esta herramienta es educativa..."
}
```

**Response 202** (cold start — entrenando modelo):

```json
{
  "status": "training",
  "detail": "Model is training"
}
```

Header: `Location: /api/py/training/status`

---

## GET /api/py/training/status

**Propósito**: Consultar el progreso del entrenamiento asíncrono.

**Response**:

```json
{
  "status": "training",
  "progress": 45,
  "total": 220,
  "result": null,
  "detail": null
}
```

| status | Significado |
|--------|-------------|
| "training" | En progreso. Cliente debe seguir polling. |
| "complete" | Entrenamiento terminado. Repetir GET /predict. |
| "error" | Falló. detail contiene el mensaje de error. |

---

## GET /api/py/stats

**Propósito**: Obtener estadísticas históricas de los sorteos.

**Response 200**:

```json
{
  "total_draws": 270,
  "date_range": { "first": "1/01/2024", "last": "9/12/2024" },
  "hot_numbers": [
    { "number": 23, "count": 53, "pct": 19.6 }
  ],
  "cold_numbers": [
    { "number": 1, "count": 20, "pct": 7.4 }
  ],
  "dream_frequencies": [
    { "dream": 3, "count": 75, "pct": 27.8 }
  ]
}
```

---

## GET /api/py/provenance

**Propósito**: Obtener información de procedencia de los datos.

**Response 200**:

```json
{
  "source_url": "https://docs.google.com/spreadsheets/d/...",
  "retrieved_at": "2026-06-05T15:24:49Z",
  "parser_version": "0.1.0"
}
```

---

## TypeScript Types (types/api.ts)

Ver [data-model.md](../data-model.md) para la definición completa de tipos TypeScript.
