# Research: ML Frankenstein Post-Filter

**Phase**: 0 — Outline & Research
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Decisions

### Filter strategy

- **Decision**: Generar top_n=10, evaluar con score_combo, filtrar zona ideal, elegir mejor
- **Rationale**: Es el enfoque más simple y efectivo. No requiere entrenar un segundo modelo ni modificar el pipeline existente.
- **Alternatives considered**: Ponderar la puntuación Frankenstein en la probabilidad del ML (más complejo, introduce hiperparámetros), entrenar un modelo conjunto (demasiado pesado).

### Score for tie-breaking

- **Decision**: Usar probabilidad media del modelo ML (confidence promedio de los 6 números)
- **Rationale**: Si dos candidatos tienen la misma puntuación Frankenstein, el que el ML considera más probable es mejor.

### Zona ideal

- **Decision**: 25-35/42 (rango documentado del motor Frankenstein)
- **Rationale**: La mayoría de sorteos reales caen en este rango. Es el mismo rango que usa el Generador EuroDreams.
