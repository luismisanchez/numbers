# Data Model: Frontend ML Dashboard

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Overview

Este es un frontend de visualización — no hay entidades de dominio persistentes. Los "datos" son las respuestas de los endpoints de la API FastAPI y los componentes que las presentan.

## Componentes UI

### DashboardPage

| Propiedad | Tipo | Descripción |
|-----------|------|-------------|
| route | `/ml-dashboard` | Ruta de la página en App Router |
| sections | PredictionCard → StatsSection → ProvenanceBlock | Orden scrollable vertical |
| layout | Client Component | `use client` — fetch de datos desde el navegador |
| states | loading, polling (cold start), data, partial_error, full_error | Estados gestionados por sección |

Coordinación:
- Carga inicial: dispara fetch a `/api/py/predict`, `/api/py/stats`, `/api/py/provenance`
- Si predict devuelve 202, inicia polling a `/api/py/training/status`
- Cada sección maneja su propio error
- Botón "Obtener nueva predicción" solo refresca la PredictionCard (no stats/provenance)

### PredictionCard

| Propiedad | Tipo | Descripción |
|-----------|------|-------------|
| numbers | `number[]` | 6 números predichos (1-40) |
| confidence | `number[]` | Confianza por número (0-1) |
| dream | `{ number: number, confidence: number }` | Número Sueño |
| report | `WalkForwardReport` | Métricas walk-forward |
| disclaimer | `string` | Texto de juego responsable (FR-004) |

Estados: loading, polling (entrenando), success, error, stale

### TrainingProgress

| Propiedad | Tipo | Descripción |
|-----------|------|-------------|
| progress | `number` | Progreso actual |
| total | `number` | Total de pasos |
| status | `"training" \| "complete" \| "error"` | Estado del entrenamiento |
| detail | `string \| null` | Mensaje de error si aplica |

Comportamiento:
- Se muestra cuando `GET /predict` devuelve 202
- Polling cada 3s a `/api/py/training/status`
- Máximo 40 intentos (~2 minutos)
- Al completarse: oculta el progress y muestra PredictionCard con datos
- Al fallar: muestra mensaje de error y botón reintentar

### StatsSection

| Propiedad | Tipo | Descripción |
|-----------|------|-------------|
| total_draws | `number` | Total de sorteos |
| date_range | `{ first: string, last: string }` | Rango de fechas |
| hot_numbers | `HotColdItem[]` | Top 10 números más frecuentes |
| cold_numbers | `HotColdItem[]` | Top 10 números menos frecuentes |
| dream_frequencies | `DreamFrequencyItem[]` | Frecuencia de números sueño (1-5) |

Estados: loading, success, error (aislado de otras secciones)

### ProvenanceBlock

| Propiedad | Tipo | Descripción |
|-----------|------|-------------|
| source_url | `string` | URL de la hoja de cálculo origen |
| retrieved_at | `string` | Fecha ISO de la última descarga |
| parser_version | `string` | Versión del parser utilizado |

Estados: loading, success, error (aislado de otras secciones)

## TypeScript Types (types/api.ts)

```typescript
interface PredictionItem {
  numbers: number[]
  confidence: number[]
}

interface DreamResponse {
  number: number
  confidence: number
}

interface WalkForwardReportResponse {
  mean_hits: number
  std_hits: number
  baseline_mean_hits: number
  improvement: number
  mae: number
  dist_distance: number
  n_draws: number
}

interface ProvenanceResponse {
  source_url: string
  retrieved_at: string
  parser_version: string
}

interface PredictionResponse {
  prediction: PredictionItem[]
  dream: DreamResponse
  report: WalkForwardReportResponse
  provenance: ProvenanceResponse
  disclaimer: string
}

interface TrainingStatusResponse {
  status: "idle" | "training" | "complete" | "error"
  progress: number
  total: number
  result: PredictionResponse | null
  detail: string | null
}

interface HealthResponse {
  status: string
  model_cached: boolean
  draws: number
  training_status: string
}

interface HotColdItem {
  number: number
  count: number
  pct: number
}

interface DreamFrequencyItem {
  dream: number
  count: number
  pct: number
}

interface StatsResponse {
  total_draws: number
  date_range: { first: string; last: string }
  hot_numbers: HotColdItem[]
  cold_numbers: HotColdItem[]
  dream_frequencies: DreamFrequencyItem[]
}
```

## API Client (lib/api/client.ts)

Wrapper tipado que abstrae los endpoints del sidecar:

```typescript
const BASE = "/api/py"

export async function fetchPrediction(method = "temporal", top = 1):
  Promise<PredictionResponse | { status: "training"; detail: string }>
  // GET /api/py/predict?method=temporal&top=1
  // Si status 202, devuelve objeto con status:"training"
  // Si status 200, devuelve PredictionResponse

export async function fetchTrainingStatus():
  Promise<TrainingStatusResponse>
  // GET /api/py/training/status

export async function fetchStats():
  Promise<StatsResponse>
  // GET /api/py/stats

export async function fetchProvenance():
  Promise<ProvenanceResponse>
  // GET /api/py/provenance

export async function fetchHealth():
  Promise<HealthResponse>
  // GET /api/py/health
```

## State Machine: Prediction Flow

```mermaid
stateDiagram-v2
    [*] --> Loading: Navegar a /ml-dashboard
    Loading --> Polling: GET /predict → 202
    Loading --> DisplayPrediction: GET /predict → 200
    Polling --> Polling: GET /training/status each 3s
    Polling --> DisplayPrediction: status: "complete"
    Polling --> Error: status: "error" o timeout 40 attempts
    DisplayPrediction --> Loading: Click "Obtener nueva predicción"
    DisplayPrediction --> Stale: (predict exists, user can refresh)
    Error --> Loading: Click "Reintentar"
```
