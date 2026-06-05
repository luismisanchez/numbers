# Feature Specification: ML Frankenstein Post-Filter

**Feature Branch**: `010-ml-frankenstein-postfilter`  
**Created**: 2026-06-05  
**Status**: Draft  
**Input**: User selection: "Implementar post-filtrado Frankenstein: ML genera top 10 candidatos, engine valida y elige la mejor combinación que cumpla las reglas estructurales en zona ideal."

## User Scenarios & Testing

### User Story 1 - Combinaciones ML filtradas por reglas estructurales (Priority: P1)

Un analista quiere que el sistema no solo genere la mejor combinación según el modelo ML, sino que además verifique que cumple las **reglas estructurales del motor Frankenstein** (suma, paridad, décadas, etc.) y, si no, elija la mejor combinación entre las top N que sí las cumplan.

**Why this priority**: El modelo ML predice números basándose en frecuencias, ignorando las reglas estructurales que sí cumple un sorteo real. Este post-filtrado asegura que la predicción final esté en la zona ideal (25-35/42 puntos Frankenstein), combinando lo mejor de ambos sistemas.

**Independent Test**: Llamar a `GET /predict?method=temporal` y verificar que la combinación devuelta tiene puntuación Frankenstein entre 25 y 35 (o en su defecto, la de mayor puntuación entre las top 10).

**Acceptance Scenarios**:

1. **Given** el modelo ML genera 10 combinaciones candidatas, **When** se filtran por puntuación Frankenstein, **Then** la combinación final está en zona ideal (25-35/42). Si hay múltiples, se elige la de mayor puntuación. Si ninguna está en zona ideal, se elige la de mayor puntuación entre las 10.

2. **Given** el modelo genera 10 candidatos, **When** se evalúa cada uno con `score_combo()`, **Then** la combinación final tiene puntuación Frankenstein >= a la que tendría la top-1 sin filtrar.

---

### Edge Cases

- **Ninguna en zona ideal**: Si las 10 combinaciones están fuera de la zona ideal (ej: todas <25), se devuelve la de mayor puntuación Frankenstein.
- **Menos de 10 candidatos**: Si el modelo no puede generar 10 combinaciones (pocos datos), se filtran las que existan.
- **Empate**: Si dos combinaciones tienen la misma puntuación Frankenstein, se elige la que tenga mejor `score_ml` (probabilidad media del modelo ML).
- **Modelo baseline vs Frankenstein**: Este post-filtrado funciona igual para ambos modelos (el filtro es puramente del engine, no del ML).

## Requirements

### Functional Requirements

- **FR-001**: El sistema DEBE generar al menos 10 combinaciones candidatas usando el modelo ML (`predict_combination` con `top_n=10`) en lugar de 1.
- **FR-002**: El sistema DEBE evaluar cada candidato con `score_combo()` del engine Frankenstein y asignarle una puntuación (0-42).
- **FR-003**: El sistema DEBE seleccionar la combinación final así: primero filtrar candidatos en zona ideal (25-35); si hay varios, el de mayor puntuación; si ninguno, el de mayor puntuación entre todos.
- **FR-004**: En caso de empate en puntuación Frankenstein, se DESEMPATA usando la probabilidad media del modelo ML (mayor es mejor).
- **FR-005**: El endpoint `GET /predict` debe devolver la combinación filtrada, con el mismo formato de respuesta que antes (sin cambios en la API).
- **FR-006**: El disclaimer y la procedencia de datos no se modifican.

### Key Entities

- **FrankensteinFilter**: Función en `predict.py` que recibe una lista de N candidatos del ML, los puntúa con `score_combo()`, filtra por zona ideal y elige el ganador.

## Success Criteria

- **SC-001**: La combinación devuelta tiene puntuación Frankenstein >= a la top-1 sin filtrar.
- **SC-002**: La combinación devuelta está en zona ideal (25-35/42) si al menos un candidato la alcanza.
- **SC-003**: El tiempo de respuesta no aumenta más de 50ms (score_combo es instantáneo para 10 combinaciones).
- **SC-004**: El formato de respuesta de /predict es idéntico al actual.

## Assumptions

- **Solo cambia predict.py**: La modificación es exclusivamente en `predict_combination()`, donde se genera `top_n=10` y se añade el post-filtro. No se tocan train.py, evaluate.py, ni el frontend.
- **score_combo ya existe**: La función del engine está probada y validada contra 270 sorteos históricos.
- **Zona ideal 25-35**: Rango documentado del motor Frankenstein donde caen la mayoría de los sorteos reales.
- **El nombre de la combinación no cambia**: La predicción sigue llamándose "temporal" (method=temporal). El filtro es interno, no un método nuevo.
