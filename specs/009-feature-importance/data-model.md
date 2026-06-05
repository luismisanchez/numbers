# Data Model: Feature Importance Explorer

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Overview

Dos nuevas entidades: un schema de respuesta para el endpoint, y un componente React para el gráfico.

## API Schema

```json
{
  "features": [
    {"name": "gap_01", "importance": 0.0342, "category": "gaps"},
    {"name": "freq10_15", "importance": 0.0281, "category": "frecuencias"},
    {"name": "autocorr", "importance": 0.0012, "category": "meta"},
    {"name": "score_total", "importance": 0.0053, "category": "frankenstein"}
  ],
  "n_features": 172,
  "model_type": "baseline",
  "n_estimators": 40
}
```

### FeatureImportanceResponse

| Campo | Tipo | Descripción |
|-------|------|-------------|
| features | list[FeatureItem] | Array ordenado por importance descendente |
| n_features | int | Total de features del modelo (162 o 172) |
| model_type | str | "baseline" o "frankenstein" |
| n_estimators | int | 40 (número de salidas del MultiOutputClassifier) |

### FeatureItem

| Campo | Tipo | Descripción |
|-------|------|-------------|
| name | str | Nombre legible de la feature (gap_01, freq10_15, autocorr, ...) |
| importance | float | Importancia promedio 0-1 (normalizada por sklearn) |
| category | str | "gaps" \| "frecuencias" \| "meta" \| "frankenstein" |

## Component Props

### FeatureImportanceChart

```typescript
interface FeatureImportanceChartProps {
  features: Array<{
    name: string
    importance: number
    category: "gaps" | "frecuencias" | "meta" | "frankenstein"
  }>
  loading: boolean
  error: string | null
}
```

### Category Colors

| Categoría | Tailwind | Hex |
|-----------|----------|-----|
| gaps | bg-blue-400 | #60a5fa |
| frecuencias | bg-emerald-400 | #34d399 |
| meta | bg-amber-400 | #fbbf24 |
| frankenstein | bg-pink-400 | #f472b6 |

## State Flow

```mermaid
flowchart LR
    A[MLDashboardPage mount] --> B[fetchFeatureImportance]
    B --> C{Model cached?}
    C -->|No| D[skip - no chart shown]
    C -->|Sí| E[Render FeatureImportanceChart]
    E --> F[Top 15 bars with colors]
```
