# Implementation Plan: ML Frankenstein Post-Filter

**Branch**: `010-ml-frankenstein-postfilter` | **Date**: 2026-06-05 | **Spec**: [spec.md](spec.md)

## Summary

Tras generar las 10 mejores combinaciones con el modelo ML, aplicar `score_combo()` del engine Frankenstein a cada una, filtrar por zona ideal (25-35/42) y elegir la mejor. Un solo cambio en `predict_combination()`.

## Technical Context

**Language/Version**: Python 3.14 (uv)  
**Primary Dependencies**: Ninguna nueva — reutiliza `score_combo()` existente  
**Storage**: N/A  
**Testing**: curl + score_combo validation  
**Target Platform**: Linux (backend FastAPI)  
**Project Type**: Post-procesamiento de predicción (backend-only)  
**Performance Goals**: <50ms adicionales (score_combo es O(1) para 10 combinaciones)  
**Constraints**: No cambiar API, frontend, ni formato de respuesta

## Constitution Check

*GATE: Must pass before Phase 0 research. ✅ Re-checked after Phase 1 design.*

- [x] **Statistical Foundation**: El filtro por zona ideal se basa en la distribución observada de sorteos reales (Principio I).
- [x] **Historical Alignment**: score_combo usa pesos basados en frecuencia histórica (Principio II).
- [x] **Overfitting Prevention**: El post-filtro no entrena — solo selecciona entre candidatos ya generados. No introduce nuevo overfitting.
- [x] **Responsible Disclosure**: Sin cambios en disclaimer. (Principio IV)
- [x] **Formal Validation**: La validación es automática: score_combo evalúa cada candidato. (Principio V)
- [x] **Data Integrity**: Sin cambios en datos. (Principio VI)

## Project Structure

### Documentation

```text
specs/010-ml-frankenstein-postfilter/
├── plan.md             # This file
├── spec.md             # Feature specification
├── research.md         # Phase 0 — filter decisions
├── data-model.md       # Phase 1 — filter function spec
├── quickstart.md       # Phase 1 — validation guide
├── contracts/          # Phase 1 — (sin cambios en API)
└── tasks.md            # Phase 2 — task breakdown
```

### Source Code

```text
backend/eurodreams/ml/
├── predict.py          # MODIFICADO: predict_combination() añade post-filtro Frankenstein
├── train.py            # SIN CAMBIOS
├── evaluate.py         # SIN CAMBIOS
├── persistence.py      # SIN CAMBIOS
└── frankenstein_features.py  # SIN CAMBIOS
```
