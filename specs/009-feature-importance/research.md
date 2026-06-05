# Research: Feature Importance Explorer

**Phase**: 0 — Outline & Research
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Decisions

### How to extract importances from MultiOutputClassifier

- **Decision**: Acceder a `model.estimators_` (lista de 40 `RandomForestClassifier`), cada uno con `feature_importances_`. Promediar los 40 arrays.
- **Rationale**: `MultiOutputClassifier` almacena los 40 estimadores internos en `.estimators_`. Cada uno tiene `feature_importances_` (array de longitud = n_features). El promedio simple da la importancia agregada de cada feature a través de todos los números.
- **Alternatives considered**: Usar `permutation_importance` (mucho más lento, computacionalmente costoso), usar solo un estimador (pierde información de los otros 39).

### Feature naming

- **Decision**: Usar nombres descriptivos tipo `gap_01`, `freq10_01`, `freq30_01`, `freq_all_01`, `autocorr`, `draw_idx`, `score_sum`, `score_total`, etc.
- **Rationale**: Los nombres deben ser legibles en el gráfico. El prefijo indica la categoría (gap, frecuencia, meta, frankenstein), el sufijo el número (01-40).
- **Format**: `{categoria}_{numero:02d}` para features por-número, nombre simple para globales.

### Category mapping

| Prefijo | Categoría | Color |
|---------|-----------|-------|
| `gap_` | gaps | blue-400 |
| `freq10_`, `freq30_`, `freq_all_` | frecuencias | emerald-400 |
| `autocorr`, `draw_idx` | meta | amber-400 |
| `score_` | frankenstein | pink-400 |

### Top-N display

- **Decision**: Mostrar 15 features en el gráfico (configurable vía query param `?top=15`).
- **Rationale**: 15 es el punto óptimo entre informativo y legible. El endpoint devuelve todas para quien quiera el JSON completo.

### Where to add the chart in the dashboard

- **Decision**: Dentro de `MLMetricsPanel`, al final del todo (después de la sección de procedencia).
- **Rationale**: Es información complementaria que no interfiere con la predicción, stats o provenance. Al estar dentro del panel derecho, hereda el mismo estilo visual.

## Dependencies

Ninguna nueva. sklearn ya expone `feature_importances_` en `RandomForestClassifier`.
