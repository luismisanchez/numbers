# Implementation Plan: Frankenstein ML Features

**Branch**: `008-frankenstein-ml-features` | **Date**: 2026-06-05 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/008-frankenstein-ml-features/spec.md`

## Summary

Enriquecer el feature vector del modelo ML temporal con las 9 puntuaciones del motor Frankenstein (score por regla y score total). Mantener RandomForest como algoritmo base. Ejecutar walk-forward comparativo con/sin features para decidir si el nuevo modelo es superior. Sin cambios en API ni frontend.

## Technical Context

**Language/Version**: Python 3.14 (via uv) — sin cambios  
**Primary Dependencies**: Ninguna nueva — reutiliza `eurodreams.engine.generator.score_combo` existente  
**Storage**: N/A — solo nuevo código Python en eurodreams/ml/  
**Testing**: Walk-forward validation comparativo (con/sin features) con misma semilla  
**Target Platform**: Linux (mismo backend que el modelo actual)  
**Project Type**: Refactorización de features ML (backend-only)  
**Performance Goals**: Mismo tiempo de entrenamiento (~90s). Añadir 9 features no incrementa significativamente el costo.  
**Constraints**: No cambiar API, frontend, ni persistencia del modelo. La comparación debe ser determinista (misma semilla).  
**Scale/Scope**: ~220 muestras walk-forward, ~174 features (antes 165). 3 nuevas funciones Python.

## Constitution Check

*GATE: Must pass before Phase 0 research. ✅ Re-checked after Phase 1 design.*

- [x] **Statistical Foundation**: Las reglas Frankenstein ya están validadas contra datos históricos (Principio I). Añadirlas como features no introduce nueva lógica estadística — solo expone patrones existentes al modelo.
- [x] **Historical Alignment**: Las reglas usan pesos basados en frecuencia histórica (Principio II). El modelo ML puede aprender a ponderarlos mejor.
- [x] **Overfitting Prevention**: Se añaden solo 9 features a 165 existentes (~5%). La validación walk-forward con/sin features detectará overfitting. Si empeora, se descarta (FR-005).
- [x] **Responsible Disclosure**: Sin cambios en disclaimer (FR-007). (Principio IV)
- [x] **Formal Validation**: La comparación walk-forward con misma semilla cumple el requisito de validación formal (Principio V).
- [x] **Data Integrity**: Los datos de entrada no cambian. Solo se añaden features derivadas de funciones ya validadas. (Principio VI)

## Project Structure

### Documentation (this feature)

```text
specs/008-frankenstein-ml-features/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0 — feature engineering decisions
├── data-model.md        # Phase 1 — functions and data flow
├── quickstart.md        # Phase 1 — validation guide
├── contracts/           # Phase 1 — (sin cambios en API)
└── tasks.md             # Phase 2 — task breakdown
```

### Source Code (repository root)

```text
backend/eurodreams/ml/
├── train.py             # MODIFICADO: _build_temporal_training_data() añade features Frankenstein
├── evaluate.py          # MODIFICADO: walk_forward_validation() acepta flag compare para ejecución dual
├── predict.py           # SIN CAMBIOS (usa train_temporal_model internamente)
├── persistence.py       # SIN CAMBIOS
└── frankenstein_features.py  # NUEVO: compute_frankenstein_features(draw_numbers) → dict[str, float]
```

**Structure Decision**: Se crea `frankenstein_features.py` como módulo independiente para aislar la lógica de cómputo de las 9 reglas. `train.py` importa y usa la nueva función en `_build_temporal_training_data()`. `evaluate.py` añade un modo de comparación dual.

## Complexity Tracking

> No se requieren — todas las violaciones de la Constitution Check están justificadas o no aplican.
