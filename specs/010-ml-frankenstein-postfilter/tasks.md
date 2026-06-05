---
description: "Task list for ML Frankenstein Post-Filter implementation"
---

# Tasks: ML Frankenstein Post-Filter

**Input**: Design documents from `/specs/010-ml-frankenstein-postfilter/`

---

## Phase 1: Foundational (Blocking Prerequisites)

**Purpose**: Entender la interfaz de score_combo y la sección de predict_combination a modificar

- [ ] T001 Leer predict_combination() en backend/eurodreams/ml/predict.py para identificar dónde se genera la lista de candidatos (líneas ~162-190) y cómo modificar top_n y añadir el post-filtro

---

## Phase 2: User Story 1 - ML genera, engine filtra (Priority: P1) 🎯 MVP

**Goal**: La predicción ML pasa por un filtro Frankenstein que asegura la zona ideal (25-35/42)

**Independent Test**: `curl /predict?method=temporal` → combinación con score_combo() entre 25 y 35

### Implementation

- [ ] T002 [US1] Cambiar llamada a `predict_combination` en predict.py de `top_n=1` a `top_n=10` (en el bloque _needs_retrain: generar 10 candidatos en lugar de 1 para tener un pool que filtrar)
- [ ] T003 [US1] Implementar función _apply_frankenstein_filter(candidates: list[dict]) en predict.py: para cada candidato llama a score_combo(numbers), filtra zona ideal (25-35), selecciona el de mayor puntuación, en caso de empate usa mayor confianza media, si ningún candidato está en zona ideal usa el de mayor puntuación total
- [ ] T004 [US1] Integrar el filtro en predict_combination: después de generar las 10 combinaciones y predecir el dream number, aplicar _apply_frankenstein_filter() a la lista de candidatos y usar la combinación seleccionada como resultado final

**Checkpoint**: User Story 1 complete — predicción filtrada por engine Frankenstein

---

## Phase 3: Polish & Cross-Cutting Concerns

**Purpose**: Validación

- [ ] T005 Validación: curl /predict → combinación en zona ideal (25-35). Verificar que el formato de respuesta es idéntico. Verificar que stats, provenance, health siguen funcionando

---

## Dependencies

- Phase 1 → Phase 2 (understanding the code)
- Phase 2 → Phase 3 (validation)
- T002, T003, T004 son secuenciales (mismo archivo)

---

## Implementation Strategy

Un solo archivo modificado: `backend/eurodreams/ml/predict.py`. ~15 líneas nuevas.
