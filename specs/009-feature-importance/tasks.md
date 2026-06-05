---
description: "Task list for Feature Importance Explorer implementation"
---

# Tasks: Feature Importance Explorer

**Input**: Design documents from `/specs/009-feature-importance/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

## Path Conventions

- Backend: `backend/eurodreams/ml/` (service) and `backend/api/` (routers/schemas)
- Frontend: `app/ml-dashboard/components/` and `lib/api/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Preparar schemas y tipos

- [ ] T001 Añadir FeatureImportanceResponse y FeatureItem schemas en backend/api/schemas/responses.py: dos nuevos dataclasses Pydantic, FeatureItem con campos name: str, importance: float, category: str y FeatureImportanceResponse con features: list[FeatureItem], n_features: int, model_type: str, n_estimators: int
- [ ] T002 Añadir tipos FeatureImportanceItem y FeatureImportanceResponse en types/api.ts: interfaces TypeScript que reflejen los schemas del backend

**Note**: No se requieren nuevas dependencias npm o Python.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Implementar lógica backend

- [ ] T003 [P] Añadir método get_feature_importance(top: int = 15) en backend/api/services/ml_service.py: accede a self._model.estimators_ (lista de 40 RandomForestClassifier), promedia sus feature_importances_, genera nombres y categorías, ordena por importancia descendente, devuelve top-N. Si el modelo no está cacheado, devuelve None
- [ ] T004 [P] Crear router backend/api/routers/importance.py con GET /api/py/feature-importance: llama a ml_service.get_feature_importance(), si es None devuelve 202, si OK devuelve 200 con FeatureImportanceResponse. Registrar router en api/main.py

**Checkpoint**: Endpoint funcional — `curl localhost:8000/api/py/feature-importance` devuelve JSON con importancias

---

## Phase 3: User Story 1 - Ver importancia de features (Priority: P1) 🎯 MVP

**Goal**: El ML Dashboard muestra un gráfico de barras horizontales con las top 15 features

**Independent Test**: Navegar a `/ml-dashboard`, bajo métricas y procedencia se ven barras coloreadas por categoría

### Implementation for User Story 1

- [ ] T005 [P] [US1] Añadir fetchFeatureImportance() en lib/api/client.ts: GET /api/py/feature-importance, devuelve FeatureImportanceResponse o null (si 202)
- [ ] T006 [P] [US1] Crear FeatureImportanceChart en app/ml-dashboard/components/FeatureImportanceChart.tsx: barras horizontales con Tailwind — cada barra tiene nombre a izquierda, barra proporcional con color de categoría, valor numérico a derecha. Props: features, loading, error. Estados: loading (spinner), error (mensaje), datos (15 barras)
- [ ] T007 [US1] Integrar FeatureImportanceChart en MLMetricsPanel.tsx: al final del panel (después de procedencia), añadir sección "Importancia de Features" con el componente. Pasarle los datos desde page.tsx mediante fetchFeatureImportance en el useEffect

**Checkpoint**: User Story 1 complete — gráfico visible en el dashboard

---

## Phase 4: Polish & Cross-Cutting Concerns

**Purpose**: Validación final

- [ ] T008 Validación: curl endpoint → 200 con importancias correctas (suma ~1.0, orden descendente). Navegar a /ml-dashboard → barras visibles con colores correctos. Verificar que stats, provenance y boleto no se ven afectados

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup — T003+T004 son [P] (diferentes archivos)
- **User Story 1 (Phase 3)**: Depends on Foundational — T005+T006 son [P]
- **Polish (Phase 4)**: Depends on all

### Parallel Opportunities

- T003 (ml_service.py) + T004 (router importance.py) — different files
- T005 (client.ts) + T006 (chart component) — different files

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1: T001+T002 (schemas + types)
2. Phase 2: T003+T004 (backend) — parallel
3. Phase 3: T005+T006+T007 (frontend) — [P] for T005+T006
4. Phase 4: T008 (validation)

---

## Notes

- Las importancias sklearn ya suman ~1.0 (normalización interna)
- Los colores por categoría: gaps=blue-400, frecuencias=emerald-400, meta=amber-400, frankenstein=pink-400
- El endpoint acepta ?top=N para configurar cuántas features devolver
