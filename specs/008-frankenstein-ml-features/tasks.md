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

- [ ] T001 Crear backend/eurodreams/ml/frankenstein_features.py con función compute_frankenstein_features(numbers: list[int]) → dict[str, float]: para cada sorteo histórico (6 números + Número Sueño), llama a score_combo() del engine existente y devuelve las 9 puntuaciones individuales (score_sum, score_parity, score_decades, score_endings, score_rows, score_columns, score_consecutiveness, score_gaps, score_neighbors) más score_total

**Note**: No se requieren nuevas dependencias. score_combo() ya existe en eurodreams/engine/generator.py.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Verificar que score_combo() funciona correctamente para todos los sorteos históricos

- [ ] T002 Verificar que score_combo() acepta un array de 6 números + Número Sueño (7 elementos) y devuelve las 9 puntuaciones individuales con sus pesos. Ejecutar prueba rápida: uv run python3 -c "from eurodreams.engine.generator import score_combo; print(score_combo([1,8,15,22,30,37,3]))"

**Checkpoint**: Foundation ready — módulo Frankenstein y engine verificados

---

## Phase 3: User Story 1 - Mejorar precisión con reglas estructurales (Priority: P1) 🎯 MVP

**Goal**: El modelo ML se entrena con ~174 features (165 existentes + 10 Frankenstein) y se compara contra el modelo base

**Independent Test**: Ejecutar walk-forward comparativo con/sin features. El mean_hits con features debe ser >= al sin features (misma semilla)

### Implementation for User Story 1

- [ ] T003 [US1] Modificar _build_temporal_training_data() en backend/eurodreams/ml/train.py: añadir parámetro use_frankenstein: bool = True. Cuando es True, para cada sorteo en el training set llama a compute_frankenstein_features() y concatena los 10 scores al feature vector (al final). Cuando es False, mantiene el comportamiento actual
- [ ] T004 [US1] Modificar train_temporal_model() en backend/eurodreams/ml/train.py: añadir parámetro use_frankenstein: bool = True que se pasa a _build_temporal_training_data()
- [ ] T005 [US1] Crear función run_comparison(df, n_jobs=4) en backend/eurodreams/ml/evaluate.py que entrena dos modelos (use_frankenstein=True y False) con la misma semilla, ejecuta walk-forward en ambos, y devuelve ComparisonReport con winner, mean_hits_diff, y ambos WalkForwardReport
- [ ] T006 [US1] Actualizar predict_combination() en backend/eurodreams/ml/predict.py para que en el primer entrenamiento (cuando _needs_retrain es True) ejecute run_comparison() y use el modelo ganador. Si el ganador es "frankenstein", entrena el modelo con features y lo guarda. Si es "baseline" o "tie", entrena sin features (comportamiento actual)

**Checkpoint**: User Story 1 complete — modelo comparado y mejor modelo desplegado

---

## Phase 4: User Story 2 - Mantener modelo si no mejora (Priority: P2)

**Goal**: Si las features no mejoran el modelo, el sistema sigue funcionando exactamente igual que antes

**Independent Test**: Ejecutar comparación cuando las features no mejoran. El modelo final debe ser idéntico al actual (sin features)

### Implementation for User Story 2

- [ ] T007 [US2] Implementar lógica de decisión en predict_combination(): cuando run_comparison() determina que el ganador es "baseline" o "tie", el pipeline entrena el modelo sin features (use_frankenstein=False) y lo guarda. El comportamiento del modelo es idéntico al actual. La comparación solo ocurre una vez (en el primer entrenamiento) y el resultado se persiste para no repetir la comparación en cada reentrenamiento

**Checkpoint**: User Story 2 complete — modelo actual preservado si las features no mejoran

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Validación final

- [ ] T008 Validación completa: force_retrain desde el ML Dashboard, verificar que el entrenamiento funciona, que la respuesta de /predict tiene el mismo formato, y que stats/provenance no se ven afectados. Ejecutar run_comparison manualmente y verificar que el reporte muestra métricas coherentes

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion
- **User Story 1 (Phase 3)**: Depends on Foundational — T003+T004 (train.py) y T005 (evaluate.py) pueden ir en paralelo porque son archivos diferentes
- **User Story 2 (Phase 4)**: Depends on US1 having predict_combination updated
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
