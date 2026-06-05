# Data Model: ML Dashboard Redesign

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Overview

Rediseño visual de 3 componentes del ML Dashboard. No hay nuevos datos ni entidades de dominio — solo cambia la presentación de los datos existentes.

## Componentes UI

### MLTicket (reemplaza PredictionCard)

Boleto blanco con matriz de números y Número Sueño, réplica visual del Generador EuroDreams.

| Prop | Tipo | Origen | Descripción |
|------|------|--------|-------------|
| numbers | `number[]` | `PredictionResponse.prediction[0].numbers` | 6 números predichos a resaltar |
| dream | `{ number: number }` | `PredictionResponse.dream` | Número Sueño a resaltar |
| loading | `boolean` | Estado local | Mostrar esqueleto si true |
| error | `string \| null` | Estado local | Mostrar error si no null |

**Estados**: loading (esqueleto/spinner), success (boleto con números), error (tarjeta rosa/roja)
**Estilo**: `bg-white rounded-3xl p-6 shadow-2xl` + barra degradada superior + grid 5×8

### MLMetricsPanel (reemplaza StatsSection + ProvenanceBlock)

Panel derecho unificado con botón de acción, métricas walk-forward, disclaimer, estadísticas y procedencia.

| Sección | Contenido | Origen |
|---------|-----------|--------|
| Botón | "Obtener nueva predicción" con gradiente | Acción local |
| Métricas | mean_hits, improvement, MAE, std_hits | `PredictionResponse.report` |
| Disclaimer | Texto de juego responsable | `PredictionResponse.disclaimer` |
| Hot Numbers | Top 10 números más frecuentes | `StatsResponse.hot_numbers` |
| Cold Numbers | Top 10 números menos frecuentes | `StatsResponse.cold_numbers` |
| Dream Frequencies | Frecuencia de sueños 1-5 | `StatsResponse.dream_frequencies` |
| Provenance | URL, fecha, versión del parser | `ProvenanceResponse` |

**Estados**: 
- Métricas + Disclaimer: disponibles solo cuando hay predicción
- Stats: loading/success/error independiente
- Provenance: loading/success/error independiente
- Cada sección con error no bloquea las demás

**Estilo**: `bg-slate-800/50 border border-slate-700 backdrop-blur-sm rounded-3xl p-6`

### MLTrainingOverlay (reemplaza TrainingProgress)

Overlay de carga que ocupa la posición del boleto durante cold start.

| Prop | Tipo | Origen |
|------|------|--------|
| progress | `number` | `TrainingStatusResponse.progress` |
| total | `number` | `TrainingStatusResponse.total` |
| status | `string` | `TrainingStatusResponse.status` |
| detail | `string \| null` | `TrainingStatusResponse.detail` |

**Comportamiento** (sin cambios respecto al original):
- Polling cada 3s a `/api/py/training/status`
- Máximo 40 intentos (~2 minutos)
- Al completarse: callback que reemplaza overlay por MLTicket
- Al fallar: muestra error con botón reintentar

**Estilo**: Mismo que el overlay actual pero adaptado al ancho de columna izquierda.

## Tipos TypeScript

Los tipos de datos se mantienen idénticos a `types/api.ts` (creados en la feature 006). No se modifican.

## State Machine

```mermaid
stateDiagram-v2
    [*] --> Loading: Navegar a /ml-dashboard
    Loading --> ColdStart: GET /predict → 202
    Loading --> Ready: GET /predict → 200
    ColdStart --> ColdStart: Polling 3s
    ColdStart --> Ready: Training complete
    ColdStart --> Error: Timeout / error
    Ready --> ColdStart: Click "Obtener nueva predicción"
    Error --> Loading: Click "Reintentar"
```

Solo cambia la presentación visual de cada estado — la máquina de estados es idéntica a la implementación actual.
