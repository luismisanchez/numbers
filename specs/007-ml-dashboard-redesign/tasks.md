---
description: "Task list for ML Dashboard Redesign feature implementation"
---

# Tasks: ML Dashboard Redesign

**Input**: Design documents from `/specs/007-ml-dashboard-redesign/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Frontend pages: `app/` at repository root
- Components: `app/ml-dashboard/components/`
- Design reference: `app/page.tsx` (Generador EuroDreams — fuente de todos los estilos)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Study design reference and prepare for refactoring

- [X] T001 Estudiar el diseño de referencia en app/page.tsx: extraer todos los estilos, clases Tailwind, colores, gradientes, animaciones y estructura HTML del boleto blanco, panel derecho, botón gradiente y sección Número Sueño

**Note**: No se requieren nuevas dependencias — todo el diseño usa Tailwind CSS existente.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Revisar los tipos y API client existentes para asegurar compatibilidad

**⚠️ CRITICAL**: Verificar que los tipos en types/api.ts y el cliente en lib/api/client.ts siguen siendo válidos

- [X] T002 Verificar que todos los tipos de datos usados por los nuevos componentes (PredictionResponse, StatsResponse, ProvenanceResponse, TrainingStatusResponse) están exportados correctamente desde types/api.ts

**Checkpoint**: Foundation ready — tipos verificados, diseño de referencia estudiado

---

## Phase 3: User Story 1 - Ver predicción ML con diseño de boleto (Priority: P1) 🎯 MVP

**Goal**: El ML Dashboard muestra la predicción temporal con el layout de dos columnas y el diseño visual del Generador EuroDreams: boleto blanco a la izquierda, panel oscuro de métricas a la derecha

**Independent Test**: Navegar a `http://localhost:3000/ml-dashboard` — se ve un boleto blanco (iguala al Generador en calidad visual) con los números ML resaltados, y un panel derecho con botón gradiente, métricas y disclaimer

### Implementation for User Story 1

- [X] T003 [US1] Crear MLTicket en app/ml-dashboard/components/MLTicket.tsx: boleto blanco réplica del Generador — fondo blanco (bg-white rounded-3xl), barra degradada rosa-púrpura superior, título "EuroDreams", grid 5×8 de números 1-40 con los 6 predichos resaltados (gradiente rosa-púrpura, scale-110, ring blanco), Número Sueño en sección ámbar con círculos. Props: numbers, dream, loading, error, onRefresh. Estados: loading, success, error
- [X] T004 [P] [US1] Crear MLMetricsPanel en app/ml-dashboard/components/MLMetricsPanel.tsx: panel derecho unificado réplica del estilo de Auditoría Matemática — botón gradiente "Obtener nueva predicción" (from-pink-500 via-purple-500 to-indigo-500, hover scale, blur), métricas walk-forward en tarjetas oscuras (mean_hits, improvement, MAE, std_hits con colores verde/ámbar/rojo), disclaimer (FR-004), y contenedores para estadísticas y procedencia con estados de carga (spinner) hasta que los datos estén disponibles. Props: prediction, stats, provenance, loading states, onRefresh
- [X] T005 [US1] Crear MLTrainingOverlay en app/ml-dashboard/components/MLTrainingOverlay.tsx: overlay de cold start que ocupa la columna izquierda — spinner animado, texto "Entrenando modelo...", polling cada 3s a fetchTrainingStatus con máximo 40 intentos, barra de progreso, estado error con botón reintentar. Props: onComplete, onError (misma interfaz que TrainingProgress actual)
- [X] T006 [US1] Actualizar app/ml-dashboard/page.tsx: layout de dos columnas (md:grid-cols-12) — izquierda (col-span-5) con MLTicket o MLTrainingOverlay, derecha (col-span-7) con MLMetricsPanel. Carga stats y provenance en segundo plano. Botón "Obtener nueva predicción" en panel derecho dispara refresh de predicción. Fondo bg-slate-950 con gradiente radial consistente

**Checkpoint**: User Story 1 complete — dashboard con diseño de boleto funcional

---

## Phase 4: User Story 2 - Ver estadísticas y procedencia integradas (Priority: P2)

**Goal**: El panel derecho incluye estadísticas históricas (hot/cold numbers, dream frequencies) y bloque de procedencia, todo en el mismo estilo visual oscuro

**Independent Test**: En el panel derecho, bajo las métricas y el disclaimer, se ven tarjetas oscuras con hot/cold numbers, dream frequencies, y bloque de procedencia

### Implementation for User Story 2

- [X] T007 [P] [US2] Integrar sección de estadísticas en MLMetricsPanel: añadir HotNumbers (top 10 en verde con icono TrendingUp), ColdNumbers (top 10 en rojo con icono TrendingDown), y DreamFrequencies (grid 5 columnas con %) dentro del panel derecho, con carga independiente y manejo de error por sección. Consume fetchStats desde lib/api/client.ts (ya existente)
- [X] T008 [US2] Integrar bloque de procedencia en MLMetricsPanel: añadir ProvenanceBlock (source_url acortada, retrieved_at, parser_version) como sección dentro del panel derecho, con iconos ExternalLink, Calendar, Code. Consume fetchProvenance. Manejo de error independiente

**Checkpoint**: User Story 2 complete — panel derecho completo con todo el contenido

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Limpieza de componentes antiguos y validación visual final

- [X] T009 Eliminar componentes antiguos: borrar app/ml-dashboard/components/PredictionCard.tsx, TrainingProgress.tsx, StatsSection.tsx, ProvenanceBlock.tsx (ya reemplazados por MLTicket, MLTrainingOverlay, MLMetricsPanel)
- [X] T010 Validación visual completa según quickstart.md: layout 2 columnas, fidelidad visual del boleto vs Generador, botón gradiente, métricas, cold start, responsive (<768px apilamiento), estadísticas, procedencia, errores por sección

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion
- **User Story 1 (Phase 3)**: Depends on Foundational completion
- **User Story 2 (Phase 4)**: Depends on US1 (MLMetricsPanel debe existir antes de añadirle stats/provenance)
- **Polish (Phase 5)**: Depends on all user stories complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Phase 2 — 4 tasks (T003-T006)
- **User Story 2 (P2)**: Depends on US1 having MLMetricsPanel structure — adds content to existing panel

### Within Each User Story

- Components before page integration
- Core visual (ticket) before auxiliary (stats)
- Test visually before moving on

### Parallel Opportunities

- T003 (MLTicket) and T004 (MLMetricsPanel) — can run in parallel (different files)
- T007 (stats in panel) and T008 (provenance in panel) — can run in parallel (different sections of same file)

---

## Parallel Example: User Story 1

```bash
# Launch core components together:
Task: "Create MLTicket in app/ml-dashboard/components/MLTicket.tsx"
Task: "Create MLMetricsPanel in app/ml-dashboard/components/MLMetricsPanel.tsx"
```

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: T001 (study reference)
2. Complete Phase 2: T002 (verify types)
3. Complete Phase 3: T003-T006 (MLTicket, MLMetricsPanel, MLTrainingOverlay, page update)
4. **STOP and VALIDATE**: `/ml-dashboard` muestra el nuevo diseño con boleto
5. Remove old components after verification

### Incremental Delivery

1. Study reference + verify types → design foundation ready
2. Add boleto + panel + overlay → new visual identity (MVP)
3. Add stats + provenance to panel → complete feature
4. Remove old components → clean codebase

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- El diseño de referencia es app/page.tsx — todos los estilos se copian de ahí
- No se necesitan nuevas dependencias npm
- La funcionalidad (API calls, polling, error handling) no cambia — solo la presentación
- Los componentes antiguos se eliminan en Phase 5 (T009) después de verificar que los nuevos funcionan
