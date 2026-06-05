# Implementation Plan: FastAPI Sidecar API

**Branch**: `005-fastapi-sidecar-api` | **Date**: 2026-06-05 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/005-fastapi-sidecar-api/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Añadir un servidor FastAPI sidecar que expone los resultados del motor ML Python (predict_combination, predict_dream, stats, provenance) como endpoints REST para que el frontend Next.js los consuma. El servidor corre en el mismo host que Next.js en puerto 8000, y Next.js redirige `/api/py/*` a FastAPI mediante rewrites. El modelo se carga bajo demanda (no en startup). Los entrenamientos largos (~84s) usan patrón 202 Accepted + polling.

## Technical Context

**Language/Version**: Python 3.14 (via uv) + TypeScript (Next.js config rewrites)  
**Primary Dependencies**: fastapi, uvicorn[standard], pydantic (nuevas) — scikit-learn, pandas, numpy (existentes)  
**Storage**: SQLite existente (solo lectura para FastAPI) + modelo .pkl existente  
**Testing**: pytest + httpx (AsyncClient para testear endpoints FastAPI)  
**Target Platform**: Linux (mismo servidor que Next.js, loopback localhost)  
**Project Type**: REST API sidecar service  
**Performance Goals**: Predict < 1s con modelo cacheado. Startup < 1s. Primer predict (entrenamiento): ~84s con polling de progreso.  
**Constraints**: Sin base de datos adicional. Sin autenticación. Mismo host que Next.js. CORS configurado para localhost:3000 y producción.  
**Scale/Scope**: Single-user educativo. ~270 sorteos. 6 endpoints REST.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **Statistical Foundation**: FastAPI solo expone el motor ML existente como API REST. No añade nueva lógica estadística. (Principio I)
- [x] **Historical Alignment**: No modifica pesos ni calibración histórica. (Principio II)
- [x] **Overfitting Prevention**: Solo expone modelos ya validados con walk-forward. No introduce nuevos parámetros. (Principio III)
- [x] **Responsible Disclosure**: FR-008 exige disclaimer en todas las respuestas de predicción. (Principio IV)
- [x] **Formal Validation**: Expone las métricas de validación walk-forward (mean_hits, baseline, MAE, KS) que ya genera el modelo existente. (Principio V)
- [x] **Data Integrity**: Lee de la misma SQLite ya validada. El endpoint /provenance documenta source_url, retrieved_at, parser_version. (Principio VI)

## Project Structure

### Documentation (this feature)

```text
specs/005-fastapi-sidecar-api/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output
```

### Source Code (repository root)

```text
backend/
├── api/
│   ├── __init__.py          # NUEVO: módulo FastAPI
│   ├── main.py              # NUEVO: app FastAPI, router mounting, startup
│   ├── services/
│   │   ├── __init__.py      # NUEVO
│   │   └── ml_service.py    # NUEVO: MLService (carga bajo demanda, training async)
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── predict.py       # NUEVO: /predict, /training/status
│   │   ├── stats.py         # NUEVO: /stats, /provenance
│   │   └── health.py        # NUEVO: /health
│   └── schemas/
│       ├── __init__.py
│       └── responses.py     # NUEVO: Pydantic models para respuestas
├── pyproject.toml           # + fastapi, uvicorn deps
├── eurodreams/
│   ├── ml/
│   │   ├── predict.py       # EXISTENTE
│   │   ├── train.py         # EXISTENTE
│   │   └── evaluate.py      # EXISTENTE
│   └── data/
│       └── loader.py        # EXISTENTE
│
next.config.ts               # MODIFICADO: añadir rewrite /api/py/* → localhost:8000
```

**Structure Decision**: Se crea `backend/api/` como módulo independiente para el servidor FastAPI. Separado de `eurodreams/` para mantener claras las responsabilidades: `eurodreams/` es la librería de ML, `api/` es la capa HTTP. Los routers siguen el patrón estándar de FastAPI (un archivo por grupo de endpoints).

## Complexity Tracking

> No se requieren — todas las violaciones de la Constitution Check están justificadas o no aplican.
