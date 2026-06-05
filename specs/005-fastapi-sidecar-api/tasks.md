---
description: "Task list for FastAPI Sidecar API feature implementation"
---

# Tasks: FastAPI Sidecar API

**Input**: Design documents from `/specs/005-fastapi-sidecar-api/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Python backend lives under `backend/` at repository root
- FastAPI module: `backend/api/`
- FastAPI routers: `backend/api/routers/`
- FastAPI schemas: `backend/api/schemas/`
- Next.js config: `next.config.ts` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Inicialización del módulo FastAPI y dependencias

- [ ] T001 Add fastapi and uvicorn dependencies to backend/pyproject.toml
- [ ] T002 Create backend/api/__init__.py with module docstring
- [ ] T003 Create backend/api/schemas/__init__.py and backend/api/services/__init__.py with package exports

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core del sidecar que MUST estar completo antes de que las user stories puedan comenzar

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T004 Create Pydantic response schemas in backend/api/schemas/responses.py: PredictionResponse, DreamResponse, WalkForwardReportResponse, TrainingStatusResponse, HealthResponse, StatsResponse, ProvenanceResponse, ErrorResponse
- [ ] T005 [P] Implement MLService class in backend/api/services/ml_service.py: carga bajo demanda del modelo, detección de datos nuevos (FR-010), entrenamiento asíncrono en thread separado con estado compartido (threading.Lock), polling de progreso

**Checkpoint**: Foundation ready — servicio ML y schemas listos

---

## Phase 3: User Story 1 - Exponer predicción temporal por API REST (Priority: P1) 🎯 MVP

**Goal**: Frontend puede obtener predicción temporal mediante GET /api/py/predict con polling de progreso

**Independent Test**: `curl http://localhost:8000/api/py/predict?method=temporal` — devuelve 202 con Location si no hay modelo, o 200 con PredictionResponse si cacheado

### Implementation for User Story 1

- [ ] T006 [US1] Implement GET /api/py/predict endpoint in backend/api/routers/predict.py: acepta method y top como query params, delega en MLService (services/ml_service.py), devuelve 200 con PredictionResponse (incluyendo disclaimer FR-008 / Principio IV) o 202 con Location: /api/py/training/status
- [ ] T007 [US1] Implement GET /api/py/training/status endpoint in backend/api/routers/predict.py: devuelve TrainingStatusResponse con progreso actual del entrenamiento asíncrono
- [ ] T008 [US1] Create backend/api/main.py with FastAPI app: CORS middleware configurado para localhost:3000 (FR-011), inclusión de routers, lifespan handler para startup/shutdown

**Checkpoint**: User Story 1 complete — predict endpoint funcional con polling

---

## Phase 4: User Story 2 - Exponer métodos adicionales del backend (Priority: P2)

**Goal**: Frontend puede acceder a health, stats, provenance, y engine prediction via REST

**Independent Test**: `curl http://localhost:8000/api/py/health` devuelve HealthResponse, `curl http://localhost:8000/api/py/stats` devuelve StatsResponse, `curl http://localhost:8000/api/py/provenance` devuelve ProvenanceResponse

### Implementation for User Story 2

- [ ] T009 [P] [US2] Implement GET /api/py/health endpoint in backend/api/routers/health.py: devuelve estado del servidor, si el modelo está cacheado, número de draws, y estado de entrenamiento
- [ ] T010 [P] [US2] Implement GET /api/py/stats endpoint in backend/api/routers/stats.py: carga datos desde load_history(), calcula summary_statistics(), devuelve JSON con total_draws, date_range, hot_numbers, cold_numbers, dream_frequencies
- [ ] T011 [US2] Implement GET /api/py/provenance endpoint in backend/api/routers/stats.py: devuelve source_url, retrieved_at, parser_version desde la tabla provenance de SQLite

**Checkpoint**: User Story 2 complete — todos los endpoints funcionales

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Integración con Next.js, documentación, y validación final

- [ ] T012 Añadir rewrite rule en next.config.ts para redirigir /api/py/* a http://127.0.0.1:8000/api/py/*
- [ ] T013 Ejecutar validación completa: health → predict (cold) → training/status (polling) → predict (warm) → stats → provenance → engine
- [ ] T014 Actualizar backend/README.md con instrucciones para arrancar el servidor FastAPI

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories proceed in priority order (P1 → P2)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) — No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) — Depends on US1 FastAPI app structure

### Within Each User Story

- Schemas before services
- Services before endpoints
- Core endpoint before auxiliary features
- Story complete before moving to next priority

### Parallel Opportunities

- T004 (schemas) and T005 (MLService) — can run in parallel (different files)
- T009 (health) and T010 (stats) — can run in parallel (different routers)
- T009 (health) and T011 (provenance) — can run in parallel (different routers)

---

## Parallel Example: User Story 2

```bash
# Launch all US2 components together:
Task: "Implement health endpoint in backend/api/routers/health.py"
Task: "Implement stats endpoint in backend/api/routers/stats.py"
Task: "Implement provenance in backend/api/routers/stats.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T002 — deps + api/ structure)
2. Complete Phase 2: Foundational (T004-T005 — schemas + MLService)
3. Complete Phase 3: User Story 1 (T006-T008 — predict endpoint + training status + main.py)
4. **STOP and VALIDATE**: `curl http://localhost:8000/api/py/predict?method=temporal` funciona con polling
5. Demo/deploy si está listo

### Incremental Delivery

1. Complete Setup + Foundational → Core service ready
2. Add User Story 1 (predict) → Test independently → P1 done
3. Add User Story 2 (health, stats, provenance) → Test independently → P2 done
4. Add Next.js rewrite → frontend-backend integration complete

### Blocking Notes

- T006 (predict endpoint) depende de T005 (MLService)
- T007 (training status) depende de T005 (comparte estado)
- T008 (main.py) depende de T006 y T007 (incluye routers)
- T012 (Next.js rewrite) solo se puede probar cuando todos los endpoints funcionan

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- No frontend UI modifications included — deferred to future feature
