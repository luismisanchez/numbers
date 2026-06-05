# Implementation Plan: Frontend ML Dashboard

**Branch**: `006-frontend-dashboard` | **Date**: 2026-06-05 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/006-frontend-dashboard/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Añadir un dashboard frontend (nueva ruta `/ml-dashboard`) que consume la API FastAPI sidecar para mostrar predicción temporal (con polling en cold start), estadísticas históricas (hot/cold numbers, dream frequencies), y procedencia de datos. Incluye script `concurrently` para desarrollo con un solo comando y tipos TypeScript generados desde OpenAPI.

## Technical Context

**Language/Version**: TypeScript 5 (Next.js 16, React 19)  
**Primary Dependencies**: chart.js (existente), lucide-react (existente), concurrently (nuevo devDep), openapi-typescript (nuevo devDep)  
**Storage**: Ninguno — solo consume datos de la API FastAPI sidecar vía fetch  
**Testing**: Vitest + @testing-library/react (existente en proyecto)  
**Target Platform**: Navegador web moderno (Linux, mismo host que FastAPI sidecar)  
**Project Type**: Frontend SPA (página Next.js App Router)  
**Performance Goals**: Predicción < 3s con modelo cacheado (carga inicial). Polling cada 2-3s durante cold start.  
**Constraints**: Sin autenticación. Sin server-side rendering para datos de API. Mis datos debo consumirlos vía fetch cliente + rewrite de Next.js.  
**Scale/Scope**: Single-user educativo. 1 nueva ruta, 3 secciones, ~6 componentes.

## Constitution Check

*GATE: Must pass before Phase 0 research. ~~Re-check after Phase 1 design.~~ ✅ Re-checked after Phase 1 design.*

- [x] **Statistical Foundation**: N/A — frontend puro, no añade lógica estadística. (Principio I)
- [x] **Historical Alignment**: N/A — solo muestra datos ya calculados por el backend. (Principio II)
- [x] **Overfitting Prevention**: N/A — no introduce nuevos parámetros ni modelos. (Principio III)
- [x] **Responsible Disclosure**: El dashboard muestra el disclaimer obligatorio FR-004. (Principio IV)
- [x] **Formal Validation**: N/A — frontend de visualización. Las métricas walk-forward se generan en el backend. (Principio V)
- [x] **Data Integrity**: El dashboard muestra la procedencia de datos vía FR-006. No modifica ni almacena datos. (Principio VI)

## Project Structure

### Documentation (this feature)

```text
specs/006-frontend-dashboard/
├── plan.md              # This file
├── spec.md              # Feature specification (from /speckit-specify)
├── research.md          # Phase 0 — technical decisions
├── data-model.md        # Phase 1 — entities and data types
├── quickstart.md        # Phase 1 — validation guide
├── contracts/           # Phase 1 — API contracts consumed
└── tasks.md             # Phase 2 — task breakdown (from /speckit-tasks)
```

### Source Code (repository root)

```text
app/
├── ml-dashboard/
│   ├── page.tsx         # NUEVO: Dashboard page (cliente)
│   └── components/
│       ├── PredictionCard.tsx    # NUEVO: tarjeta de predicción + disclaimer
│       ├── TrainingProgress.tsx  # NUEVO: barra de progreso y polling
│       ├── StatsSection.tsx      # NUEVO: hot/cold numbers + dream freqs
│       └── ProvenanceBlock.tsx   # NUEVO: bloque de procedencia de datos

types/
└── api.ts               # NUEVO: tipos TypeScript de respuestas API

lib/
└── api/
    └── client.ts        # NUEVO: fetch wrapper tipado para endpoints

app/layout.tsx            # MODIFICADO: añadir enlace al dashboard en nav
package.json              # MODIFICADO: añadir "dev:all" script con concurrently
next.config.ts            # YA MODIFICADO: rewrite /api/py/* → localhost:8000
```

**Structure Decision**: Se crea `app/ml-dashboard/` como una nueva ruta de App Router independiente. Los componentes se mantienen en `components/` dentro de la ruta para mantenerlos colocalizados con su página. El fetch wrapper tipado va en `lib/api/` y los tipos generados en `types/api.ts`. El layout existente se modifica mínimamente para añadir un enlace de navegación.

## Complexity Tracking

> No se requieren — todas las violaciones de la Constitution Check están justificadas o no aplican.
