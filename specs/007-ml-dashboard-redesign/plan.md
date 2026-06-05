# Implementation Plan: ML Dashboard Redesign

**Branch**: `007-ml-dashboard-redesign` | **Date**: 2026-06-05 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/007-ml-dashboard-redesign/spec.md`

## Summary

Rediseñar visualmente el ML Dashboard (`/ml-dashboard`) para que use el mismo layout y lenguaje visual que la página principal del Generador EuroDreams (`/`): boleto blanco con matriz 1-40 y Número Sueño a la izquierda, panel oscuro de métricas, estadísticas y procedencia a la derecha. Solo cambia la presentación visual — la lógica de negocio, las llamadas API y el polling se mantienen intactos.

## Technical Context

**Language/Version**: TypeScript 5 (Next.js 16, React 19) — sin cambios  
**Primary Dependencies**: Ninguna nueva — solo Tailwind CSS (ya existente)  
**Storage**: N/A — solo frontend visual  
**Testing**: Inspección visual manual (comparación con diseño de referencia en app/page.tsx)  
**Target Platform**: Navegador web moderno (mismo que el dashboard actual)  
**Project Type**: Refactorización visual de componentes frontend  
**Performance Goals**: Sin cambios — misma carga de datos, mismos endpoints  
**Constraints**: Debe ser visualmente indistinguible en calidad del diseño de app/page.tsx. La funcionalidad existente no puede degradarse.  
**Scale/Scope**: 3 componentes nuevos (MLTicket, MLMetricsPanel, MLTrainingOverlay) que reemplazan a los 4 existentes (PredictionCard, StatsSection, ProvenanceBlock, TrainingProgress)

## Constitution Check

*GATE: Must pass before Phase 0 research. ✅ Re-checked after Phase 1 design.*

- [x] **Statistical Foundation**: N/A — solo cambios visuales. (Principio I)
- [x] **Historical Alignment**: N/A — solo cambios visuales. (Principio II)
- [x] **Overfitting Prevention**: N/A — solo cambios visuales. (Principio III)
- [x] **Responsible Disclosure**: El disclaimer se mantiene y se muestra de forma más prominente en el panel derecho, al estilo del Generador. (Principio IV)
- [x] **Formal Validation**: N/A — solo cambios visuales. (Principio V)
- [x] **Data Integrity**: La procedencia de datos sigue mostrándose en el panel derecho. No se modifican datos. (Principio VI)

## Project Structure

### Documentation (this feature)

```text
specs/007-ml-dashboard-redesign/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0 — design decisions
├── data-model.md        # Phase 1 — component entities
├── quickstart.md        # Phase 1 — validation guide
├── contracts/           # Phase 1 — (sin cambios, mismo contrato API)
└── tasks.md             # Phase 2 — task breakdown
```

### Source Code (repository root)

```text
app/ml-dashboard/
├── page.tsx                 # MODIFICADO: layout 2 columnas, orquestación
└── components/
    ├── MLTicket.tsx         # NUEVO: reemplaza PredictionCard — boleto blanco
    ├── MLMetricsPanel.tsx   # NUEVO: reemplaza StatsSection+ProvenanceBlock — panel derecho unificado
    └── MLTrainingOverlay.tsx # NUEVO: reemplaza TrainingProgress — overlay cold start
# Los componentes antiguos (PredictionCard, StatsSection, ProvenanceBlock, TrainingProgress)
# se eliminan o renombran tras la migración.
```

**Structure Decision**: Se crean 3 nuevos componentes con nombres ML-prefixed para distinguirlos de los antiguos. El `page.tsx` se actualiza al layout de 2 columnas. Los componentes antiguos se eliminan después de la migración.

## Complexity Tracking

> No se requieren — todas las violaciones de la Constitution Check están justificadas o no aplican.
