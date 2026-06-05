---
description: "Task list for Frankenstein ML Features implementation"
---

# Tasks: Frankenstein ML Features

**Input**: Design documents from `/specs/008-frankenstein-ml-features/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Python backend: `backend/eurodreams/ml/`
- ML engine: `backend/eurodreams/engine/`
- Existing functions to reuse: `score_combo()` in `backend/eurodreams/engine/generator.py`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Crear el módulo que computa las features Frankenstein

- [X] T001 Crear backend/eurodreams/ml/frankenstein_features.py con función compute_frankenstein_features(numbers: list[int]) → dict[str, float]: para cada sorteo histórico (6 números + Número Sueño), llama a score_combo() del engine existente y devuelve las 9 puntuaciones individuales (score_sum, score_parity, score_decades, score_endings, score_rows, score_columns, score_consecutiveness, score_gaps, score_neighbors) más score_total

**Note**: No se requieren nuevas dependencias. score_combo() ya existe en eurodreams/engine/generator.py.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Verificar que score_combo() funciona correctamente para todos los sorteos históricos

- [X] T002 Verificar que score_combo() acepta un array de 6 números + Número Sueño (7 elementos) y devuelve las 9 puntuaciones individuales con sus pesos. Ejecutar prueba rápida: uv run python3 -c "from eurodreams.engine.generator import score_combo; print(score_combo([1,8,15,22,30,37,3]))"

**Checkpoint**: Foundation ready — módulo Frankenstein y engine verificados

---

## Phase 3: User Story 1 - Mejorar precisión con reglas estructurales (Priority: P1) 🎯 MVP

**Goal**: El modelo ML se entrena con ~174 features (165 existentes + 10 Frankenstein) y se compara contra el modelo base

**Independent Test**: Ejecutar walk-forward comparativo con/sin features. El mean_hits con features debe ser >= al sin features (misma semilla)

### Implementation for User Story 1

- [X] T003 [US1] Modificar _build_temporal_training_data() en backend/eurodreams/ml/train.py: añadir parámetro use_frankenstein: bool = True. Cuando es True, para cada sorteo en el training set llama a compute_frankenstein_features() y concatena los 10 scores al feature vector (al final). Cuando es False, mantiene el comportamiento actual
- [X] T004 [US1] Modificar train_temporal_model() en backend/eurodreams/ml/train.py: añadir parámetro use_frankenstein: bool = True que se pasa a _build_temporal_training_data()
- [X] T005 [US1] Crear función run_comparison(df, n_jobs=4) en backend/eurodreams/ml/evaluate.py que entrena dos modelos (use_frankenstein=True y False) con la misma semilla, ejecuta walk-forward en ambos, y devuelve ComparisonReport con winner, mean_hits_diff, y ambos WalkForwardReport
- [X] T006 [US1] Actualizar predict_combination() en backend/eurodreams/ml/predict.py: en el primer entrenamiento (cuando _needs_retrain es True), ejecuta run_comparison() para entrenar ambos modelos (con/sin features) con la misma semilla. Según el resultado: si el ganador es "frankenstein", guarda el modelo con features; si es "baseline" o "tie", guarda el modelo sin features (comportamiento actual). La comparación solo ocurre una vez y el winner se persiste para no repetirla en cada reentrenamiento

**Checkpoint**: User Story 1 complete — modelo comparado y mejor modelo desplegado. User Story 2 integrada: si no mejora, se mantiene el modelo actual.

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Validación final

- [X] T007 Validación completa: force_retrain desde el ML Dashboard, verificar que el entrenamiento funciona, que la respuesta de /predict tiene el mismo formato, y que stats/provenance no se ven afectados. Ejecutar run_comparison manualmente y verificar que el reporte muestra métricas coherentes

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion
- **User Story 1 (Phase 3)**: Depends on Foundational — T003+T004 (train.py) y T005 (evaluate.py) pueden ir en paralelo porque son archivos diferentes
- **Polish (Phase 5)**: Depends on all user stories complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Phase 2 — 4 tasks (T003-T006)
- **User Story 2 (P2)**: Integrated into T006/T007 (lógica condicional dentro de predict_combination)

### Within Each User Story

- Module creation before integration
- Feature computation before training pipeline
- Comparison before deployment decision

### Parallel Opportunities

- T003 (train.py) and T005 (evaluate.py) — different files, can run in parallel
- T001 (frankenstein_features.py) and T002 (verification) — can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch train.py modifications and evaluate.py comparison in parallel:
Task: "Modify _build_temporal_training_data in train.py"
Task: "Create run_comparison in evaluate.py"
```

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: T001 (create frankenstein_features.py)
2. Complete Phase 2: T002 (verify engine)
3. Complete Phase 3: T003-T006 (train.py, evaluate.py, predict.py)
4. **STOP and VALIDATE**: run_comparison muestra resultado, modelo desplegado correctamente

### Incremental Delivery

1. Create feature computation module + verify engine → foundation ready
2. Add features to training pipeline + comparison → model with Frankenstein (MVP)
3. Add conditional deployment logic → safe fallback if no improvement

---

## Notes

- No se modifican API endpoints, frontend, ni persistencia
- score_combo() ya existe y está probada contra 270 sorteos históricos
- La comparación usa la misma semilla aleatoria para ser determinista
- El resultado de la comparación (winner) se persiste para no repetir en cada reentrenamiento
- El disclaimer y la procedencia de datos no se modifican
