# Implementation Plan: Feature Importance Explorer

**Branch**: `009-feature-importance` | **Date**: 2026-06-05 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/009-feature-importance/spec.md`

## Summary

Añadir endpoint `GET /api/py/feature-importance` que exponga las importancias de features del modelo Random Forest cacheado (agregadas de los 40 estimadores), y mostrarlas como gráfico de barras horizontales en el ML Dashboard.

## Technical Context

**Language/Version**: Python 3.14 (uv) + TypeScript 5 (Next.js 16, React 19)  
**Primary Dependencies**: Ninguna nueva — sklearn ya exporta `feature_importances_`, el frontend usa Tailwind CSS  
**Storage**: N/A — solo lectura del modelo cacheado en memoria  
**Testing**: curl al endpoint + inspección visual del gráfico  
**Target Platform**: Linux (backend FastAPI) + navegador (frontend)  
**Project Type**: Endpoint + componente visual  
**Performance Goals**: Endpoint <100ms (lectura en memoria), gráfico <500ms render  
**Constraints**: El modelo debe estar cacheado. Si no lo está, devolver 202 como /predict. No modificar endpoints existentes.  
**Scale/Scope**: 40 estimadores × ~165-175 features = ~6600-7000 valores de importancia. Se agregan por promedio.

## Constitution Check

*GATE: Must pass before Phase 0 research. ✅ Re-checked after Phase 1 design.*

- [x] **Statistical Foundation**: N/A — solo lectura de pesos internos del modelo. (Principio I)
- [x] **Historical Alignment**: Las importancias reflejan lo que el modelo aprendió de los datos históricos — transparencia, no nuevo conocimiento. (Principio II)
- [x] **Overfitting Prevention**: Mostrar importancias ayuda a detectar overfitting (si una feature domina artificialmente). (Principio III)
- [x] **Responsible Disclosure**: Sin cambios en disclaimer. (Principio IV)
- [x] **Formal Validation**: Las importancias son un subproducto del modelo ya validado vía walk-forward. (Principio V)
- [x] **Data Integrity**: Los datos no se modifican — solo se leen metadatos del modelo. (Principio VI)

## Project Structure

### Documentation (this feature)

```text
specs/009-feature-importance/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0 — aggregation decisions
├── data-model.md        # Phase 1 — endpoint schema + component props
├── quickstart.md        # Phase 1 — validation guide
├── contracts/           # Phase 1 — endpoint contract
└── tasks.md             # Phase 2 — task breakdown
```

### Source Code (repository root)

```text
backend/api/
├── services/
│   └── ml_service.py             # MODIFICADO: nuevo método get_feature_importance()
├── routers/
│   └── importance.py             # NUEVO: GET /api/py/feature-importance
├── schemas/
│   └── responses.py              # MODIFICADO: nuevo FeatureImportanceResponse

app/ml-dashboard/
├── page.tsx                      # MODIFICADO: importa FeatureImportanceChart
└── components/
    ├── MLMetricsPanel.tsx        # MODIFICADO: incluye FeatureImportanceChart al final
    └── FeatureImportanceChart.tsx # NUEVO: barras horizontales Tailwind
```

## Complexity Tracking

> No se requieren — todas las violaciones de la Constitution Check están justificadas o no aplican.
