---
description: "Task list for Frontend ML Dashboard feature implementation"
---

# Tasks: Frontend ML Dashboard

**Input**: Design documents from `/specs/006-frontend-dashboard/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Frontend pages: `app/` at repository root
- Components: `app/ml-dashboard/components/`
- API types and client: `types/api.ts` and `lib/api/client.ts`
- Config: `app/layout.tsx`, `package.json`, `next.config.ts`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Instalar dependencias y crear estructura de directorios

- [X] T001 Instalar concurrently y openapi-typescript como devDependencies en package.json
- [X] T002 Crear directorios app/ml-dashboard/components/ y lib/api/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Tipos TypeScript y cliente API que US1 y US2 necesitan

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 [P] Crear tipos TypeScript en types/api.ts: PredictionItem, PredictionResponse, WalkForwardReportResponse, ProvenanceResponse, TrainingStatusResponse, HealthResponse, StatsResponse, HotColdItem, DreamFrequencyItem (ver data-model.md para definiciones exactas)
- [X] T004 [P] Crear fetch wrapper en lib/api/client.ts: funciones fetchPrediction (maneja 202 + 200), fetchTrainingStatus, fetchStats, fetchProvenance, fetchHealth — todas tipadas con los tipos de types/api.ts

**Checkpoint**: Foundation ready — tipos y cliente API listos

---

## Phase 3: User Story 1 - Ver predicción ML en el navegador (Priority: P1) 🎯 MVP

**Goal**: El usuario navega a `/ml-dashboard` y ve la predicción temporal con polling automático si el modelo está en entrenamiento

**Independent Test**: Navegar a `http://localhost:3000/ml-dashboard` — muestra predicción (6 números + Número Sueño + métricas) en <3s si el modelo está cacheado, o barra de progreso si está entrenando

### Implementation for User Story 1

- [X] T005 [US1] Crear PredictionCard en app/ml-dashboard/components/PredictionCard.tsx: muestra 6 números seleccionados en matriz 1-40, Número Sueño, métricas walk-forward (mean_hits, improvement), y disclaimer FR-004. Estados: loading, success, error
- [X] T006 [US1] Crear TrainingProgress en app/ml-dashboard/components/TrainingProgress.tsx: polling cada 3s a fetchTrainingStatus con máximo 40 intentos, barra de progreso animada, estado "Entrenando modelo..." con botón reintentar en error
- [X] T007 [US1] Crear DashboardPage en app/ml-dashboard/page.tsx (client component): orquesta PredictionCard + TrainingProgress + botón "Obtener nueva predicción". En mount: llama a fetchPrediction, si 202 muestra TrainingProgress, si 200 muestra PredictionCard. Carga stats/provenance en segundo plano. Implementar con Tailwind responsive utilities para correcto funcionamiento en móvil y escritorio (FR-010)
- [X] T008 [US1] Añadir enlace "ML Dashboard" en app/layout.tsx para navegar a /ml-dashboard. El enlace debe ser un añadido mínimo que no modifique contenido de las páginas existentes

**Checkpoint**: User Story 1 complete — dashboard funcional con predicción y polling

---

## Phase 4: User Story 2 - Ver estadísticas históricas y procedencia de datos (Priority: P2)

**Goal**: El usuario hace scroll y ve estadísticas (hot/cold numbers, dream frequencies) y bloque de procedencia

**Independent Test**: Navegar a `/ml-dashboard` y hacer scroll hacia abajo — se ven 10 números más calientes y fríos, frecuencias de sueño, y bloque de procedencia con URL, fecha y versión del parser

### Implementation for User Story 2

- [X] T009 [P] [US2] Crear StatsSection en app/ml-dashboard/components/StatsSection.tsx: consume fetchStats, muestra hot_numbers (10 más frecuentes), cold_numbers (10 menos frecuentes), dream_frequencies en tablas con %, y date_range. Estados: loading, success, error (aislado)
- [X] T010 [P] [US2] Crear ProvenanceBlock en app/ml-dashboard/components/ProvenanceBlock.tsx: consume fetchProvenance, muestra source_url (acortada/link), retrieved_at, parser_version. Estados: loading, success, error (aislado)
- [X] T011 [US2] Integrar StatsSection y ProvenanceBlock en app/ml-dashboard/page.tsx: añadir secciones debajo de PredictionCard, con carga en segundo plano y manejo de error por sección independiente

**Checkpoint**: User Stories 1 AND 2 completas — dashboard completo con predicción, stats y procedencia

---

## Phase 5: User Story 3 - Desarrollar con ambos servidores simultáneamente (Priority: P3)

**Goal**: Un desarrollador puede arrancar Next.js + FastAPI con un solo comando

**Independent Test**: Ejecutar `npm run dev:all` arranca ambos servidores y la app es accesible en `http://localhost:3000`

### Implementation for User Story 3

- [X] T012 [US3] Añadir script "dev:all" en package.json usando concurrently: `"dev:all": "concurrently \"next dev\" \"cd backend && uv run uvicorn api.main:app --port 8000\""`. Añadir .gitkeep o documentation de que openapi-typescript está disponible como devDep

**Checkpoint**: User Story 3 complete — desarrollo con un solo comando

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Validación final y verificación de integración

- [X] T013 Ejecutar `npm install` para instalar concurrently y openapi-typescript
- [X] T014 Ejecutar validación completa siguiendo quickstart.md: página carga → predicción (warm) → stats → provenance → cold start simulation → dev:all script. Verificar comportamiento responsive en viewport móvil (320px) y escritorio (1280px)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories proceed in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) — No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) — Depends on US1 having the DashboardPage structure for integration (T011 integrates into page.tsx created in T007)
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) — No dependencies on other stories

### Within Each User Story

- Types before client
- Components before page integration
- Core feature before auxiliary enhancements
- Story complete before moving to next priority

### Parallel Opportunities

- T003 (types) and T004 (API client) — can run in parallel (different files)
- T009 (StatsSection) and T010 (ProvenanceBlock) — can run in parallel (different files)

---

## Parallel Example: User Story 2

```bash
# Launch all US2 components together:
Task: "Create StatsSection in app/ml-dashboard/components/StatsSection.tsx"
Task: "Create ProvenanceBlock in app/ml-dashboard/components/ProvenanceBlock.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T002)
2. Complete Phase 2: Foundational (T003-T004)
3. Complete Phase 3: User Story 1 (T005-T008)
4. **STOP and VALIDATE**: `http://localhost:3000/ml-dashboard` muestra predicción
5. Demo/deploy si está listo

### Incremental Delivery

1. Complete Setup + Foundational → API types + client ready
2. Add User Story 1 (prediction view) → Test independently → MVP done
3. Add User Story 2 (stats + provenance) → Test independently → dashboard complete
4. Add User Story 3 (dev script) → Development experience complete

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- No frontend CSS framework installation needed — Tailwind 4 ya está configurado
- chart.js y lucide-react ya están instalados como dependencias existentes
- El rewrite /api/py/* de next.config.ts ya está configurado desde la feature 005
