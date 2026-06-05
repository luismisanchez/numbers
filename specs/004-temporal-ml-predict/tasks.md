---
description: "Task list for Predicción Temporal con ML feature implementation"
---

# Tasks: Predicción Temporal con ML

**Input**: Design documents from `/specs/004-temporal-ml-predict/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Python backend lives under `backend/` at repository root
- Library package: `backend/eurodreams/`
- ML modules: `backend/eurodreams/ml/`
- CLI module: `backend/eurodreams/cli/`
- Data loader: `backend/eurodreams/data/`
- Models: `backend/eurodreams/models/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Configuración inicial para la feature de predicción temporal

**Note**: No se requiere inicialización de proyecto — el backend Python ya existe. Solo se necesita crear el módulo `predict.py`.

- [ ] T001 Create backend/eurodreams/ml/predict.py with module docstring and function stubs

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core de ML que MUST estar completo antes de que las user stories puedan comenzar

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T002 Implement `build_temporal_features()` in backend/eurodreams/ml/train.py: genera 162 features por punto temporal (gaps[40], freq_recent_10[40], freq_recent_30[40], freq_all[40], autocorr_prev, draw_idx). Recibe DataFrame + target_idx, devuelve ndarray.
- [ ] T003 [P] Implement `train_temporal_model()` in backend/eurodreams/ml/train.py: entrena modelo final MultiOutputClassifier(RandomForestClassifier) con TODO el dataset histórico (no walk-forward — esa validación va en T004). Guarda n_draws_ como atributo del modelo. Acepta callback on_progress(current, total) para informe de progreso durante el entrenamiento.
- [ ] T004 [P] Implement `walk_forward_validation()` in backend/eurodreams/ml/evaluate.py: evalúa el modelo temporal contra todos los sorteos. Para t de 50 a N-1: train en [0..t-1], predice t, compara aciertos. Calcular baseline_mean_hits como media de aciertos de los 6 números más frecuentes en [0..t-1]. Calcular y reportar MAE y distancia de distribución (KS) entre scores predichos y reales. Devuelve WalkForwardReport con mean_hits, std_hits, baseline_mean_hits, mae, dist_distance. Acepta callback on_progress.
- [ ] T005 [P] Implement `predict_combination()` in backend/eurodreams/ml/predict.py: carga modelo temporal (o entrena si datos nuevos), construye features para el próximo sorteo, predice probabilidades con predict_proba, selecciona top-6 números por probabilidad. Devuelve PredictedCombination con confianzas.
- [ ] T006 [P] Implement `predict_dream()` in backend/eurodreams/ml/predict.py: predice Número Sueño basado en frecuencia histórica acumulada (pesos dinámicos). Devuelve (dream_number, confidence).
- [ ] T007 [P] Implement `load_model_version_info()` in backend/eurodreams/ml/persistence.py: carga modelo y extrae n_draws_ para comparar con DB actual. Devuelve dict con n_draws o None si no existe modelo.

**Checkpoint**: Foundation ready — temporal ML pipeline listo para ser usado desde CLI

---

## Phase 3: User Story 1 - Predecir la combinación más probable usando ML temporal (Priority: P1) 🎯 MVP

**Goal**: Usuario puede ejecutar `uv run eurodreams predict --method temporal` y obtener 6 números + Número Sueño con niveles de confianza

**Independent Test**: Ejecutar `uv run eurodreams predict --method temporal` — muestra 6 números en [1-40] ordenados, confianza por número, Número Sueño, progreso durante entrenamiento, disclaimer, y comparación con baseline

### Implementation for User Story 1

- [ ] T008 [US1] Implement `predict` CLI subcommand with `--method temporal` flag in backend/eurodreams/cli/commands.py: parsea args, llama a predict_combination(), formatea salida con números, confianzas, Sueño
- [ ] T009 [US1] Integrar progreso continuo (FR-014): pasar callback a train_temporal_model() y walk_forward_validation() que actualice barra de progreso en CLI (porcentaje, iteración actual/total)
- [ ] T010 [US1] Integrar detección de datos nuevos en predict (FR-013): al ejecutar predict, comparar n_draws DB vs n_draws modelo. Si hay sorteos adicionales, reentrenar automáticamente
- [ ] T011 [US1] Integrar disclaimer obligatorio (FR-008 / Principio IV): añadir mensaje de "herramienta educativa, la lotería es azar" al final de toda salida de predict
- [ ] T012 [US1] Integrar reporte de comparación con baseline, std y MAE, y flag `--min-improvement` (FR-005, FR-006, SC-002): mostrar "Walk-forward: X aciertos/sorteo (σ=Y) vs Baseline: Z. MAE: W. Mejora: +V"
- [ ] T013 [US1] Integrar validación de datos mínimos (FR-003): si DB < 50 sorteos, mostrar mensaje claro y salir
- [ ] T014 [US1] Integrar flag `--top N` (FR-011): si N > 1, mostrar N combinaciones alternativas ordenadas por confianza descendente
- [ ] T020 [US1] Incluir información de proveniencia de datos en la salida de predict (FR-009 / Principio VI): mostrar source_url, retrieved_at, parser_version de los datos históricos usados para el entrenamiento

**Checkpoint**: User Story 1 complete — `uv run eurodreams predict --method temporal` funciona end-to-end

---

## Phase 4: User Story 2 - Comparar métodos de predicción (Priority: P2)

**Goal**: Usuario puede ejecutar `uv run eurodreams predict --compare` y ver ambos métodos lado a lado

**Independent Test**: Ejecutar `uv run eurodreams predict --compare` — muestra predicción temporal (ML) y predicción clásica (engine Frankenstein) con sus respectivas confianzas/puntuaciones

### Implementation for User Story 2

- [ ] T015 [P] [US2] Implement `--method engine` flag: llama a generate_frankenstein() y score_combo() para generar combinación clásica. Formatea salida con puntuación Frankenstein (X/42)
- [ ] T016 [US2] Implement `--compare` flag: ejecuta ambos métodos secuencialmente (temporal → engine), muestra resultados lado a lado con etiquetas claras. Incluye tabla comparativa si se solicita validación histórica

**Checkpoint**: User Story 2 complete — `uv run eurodreams predict --compare` muestra ambos métodos

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Documentación, validación final, y limpieza

- [ ] T017 [P] Actualizar backend/README.md con ejemplos del comando predict
- [ ] T018 Ejecutar validación completa: predict --method temporal → predict --method engine → predict --compare
- [ ] T019 Añadir .gitignore entry para backend/eurodreams/models/temporal_model.pkl

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in priority order (P1 → P2)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) — No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) — Depends on US1 CLI infrastructure for --compare flag

### Within Each User Story

- Feature engineering before model training
- Model training before prediction
- Prediction before CLI integration
- Core before optional flags (--top N, --min-improvement)
- Story complete before moving to next priority

### Parallel Opportunities

- T003 (entrenamiento), T004 (walk-forward validation) — can run in parallel (different files, different responsibilities)
- T005 (predict_combination), T006 (predict_dream) — can run in parallel (predict.py only)
- T008 (CLI predict), T009 (progreso), T010 (detección datos), T011 (disclaimer), T020 (proveniencia) — all touch commands.py, sequential
- T015 (engine method) and T016 (compare) — can be done together (commands.py same section)

---

## Parallel Example: User Story 2

```bash
# Launch all US2 components together:
Task: "Implement --method engine flag in backend/eurodreams/cli/commands.py"
Task: "Implement --compare flag in backend/eurodreams/cli/commands.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001 — create predict.py stub)
2. Complete Phase 2: Foundational (T002-T007 — core ML pipeline)
3. Complete Phase 3: User Story 1 (T008-T014, T020 — CLI + integraciones + proveniencia)
4. **STOP and VALIDATE**: `uv run eurodreams predict --method temporal` funciona end-to-end
5. Demo/deploy si está listo

### Incremental Delivery

1. Complete Setup + Foundational → Core ML ready
2. Add User Story 1 (predict temporal) → Test independently → P1 done
3. Add User Story 2 (compare) → Test independently → P2 done

### Parallel Notes

- T005 (predict_combination) y T006 (predict_dream) pueden hacerse en paralelo
- Pero T003, T004, T007 deben completarse antes de T005
- Las tareas de CLI (T008-T016) tocan el mismo archivo commands.py → secuenciales

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- No se generan tests unitarios — no fueron solicitados en la especificación
