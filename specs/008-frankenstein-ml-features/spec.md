# Feature Specification: Frankenstein ML Features

**Feature Branch**: `008-frankenstein-ml-features`  
**Created**: 2026-06-05  
**Status**: Draft  
**Input**: User description: "Enriquecer el modelo ML temporal con las 9 reglas del motor Frankenstein como features adicionales para mejorar la predicción. Mantener RandomForest como algoritmo base."

## User Scenarios & Testing

### User Story 1 - Mejorar precisión del modelo ML con reglas estructurales (Priority: P1)

Un analista quiere que el modelo ML aprenda no solo de frecuencias numéricas (gap, repetición, autocorrelación), sino también de los **patrones estructurales** que sigue un sorteo real: suma total, paridad, distribución por décadas, terminaciones, filas, columnas, consecutividad, gaps entre números, y vecinos en el grid. Estos patrones están codificados en las 9 reglas del motor Frankenstein y han sido validados contra 270 sorteos históricos.

**Why this priority**: Es el cambio con mayor impacto potencial en precisión — añade información de dominio que el modelo actual ignora por completo. No requiere cambios en frontend, API, ni infraestructura.

**Independent Test**: Ejecutar walk-forward validation con y sin las features Frankenstein. Comparar mean_hits, improvement sobre baseline, y MAE. Reportar la diferencia.

**Acceptance Scenarios**:

1. **Given** el modelo se entrena con las nuevas features Frankenstein, **When** se ejecuta walk-forward validation, **Then** el mean_hits es superior al del modelo sin features Frankenstein (con el mismo número de árboles y misma semilla aleatoria).

2. **Given** el modelo con features Frankenstein tiene mejor mean_hits, **When** se compara la mejora sobre baseline (frecuencia), **Then** la mejora es igual o superior a la del modelo actual.

3. **Given** ambos modelos se han entrenado, **When** se comparan los MAE de distribución de puntuaciones, **Then** el MAE no es significativamente peor (el modelo no sacrifica calidad de distribución por aciertos).

---

### User Story 2 - El modelo sigue siendo útil aunque no mejore (Priority: P2)

Si las features Frankenstein no mejoran la precisión, el modelo debe seguir funcionando igual que antes. No se debe degradar el rendimiento actual.

**Why this priority**: Las loterías son inherentemente aleatorias — es posible que las reglas estructurales no aporten señal adicional. El sistema no debe empeorar.

**Independent Test**: Ejecutar walk-forward con y sin features. El mean_hits del modelo con features no es estadísticamente inferior al del modelo sin features.

**Acceptance Scenarios**:

1. **Given** las features no mejoran la precisión, **When** se despliega el nuevo modelo, **Then** el comportamiento es idéntico al anterior (mismos endpoints, misma estructura de respuesta, mismo tiempo de entrenamiento aproximadamente).

---

### Edge Cases

- **Features redundantes**: Alguna regla Frankenstein puede estar correlacionada con features existentes (ej: gap mínimo/máximo ya existe como feature numérica). La correlación no es problemática para RandomForest, pero se documentará.
- **Datos insuficientes**: Con solo 270 sorteos, añadir 9 features (~5% más) no debería afectar negativamente, pero si el modelo empeora, se descarta el cambio.
- **Reglas con peso ×1**: Las reglas variables (<75% cumplimiento histórico, como Suma) pueden tener menos poder predictivo. Se incluyen igual y se deja que el modelo decida su importancia.
- **Tiempo de entrenamiento**: Añadir features no aumenta significativamente el tiempo de entrenamiento (RandomForest escala bien con features).

## Requirements

### Functional Requirements

- **FR-001**: El modelo DEBE computar las 9 puntuaciones del motor Frankenstein (score_por_regla y score_total) para cada sorteo histórico, utilizando las mismas funciones del engine existente (`score_combo`, `RuleScore`, etc.).
- **FR-002**: El feature vector de entrenamiento DEBE incluir las 9 puntuaciones como columnas adicionales, manteniendo todos los features existentes (gaps, frecuencias, autocorrelación).
- **FR-003**: El sistema DEBE ejecutar walk-forward validation completo con los nuevos features y comparar las métricas (mean_hits, improvement, MAE, dist_distance) contra el modelo actual (sin features Frankenstein) usando la misma semilla aleatoria.
- **FR-004**: Si la comparación muestra que el modelo con features es superior o equivalente, el nuevo modelo DEBE reemplazar al actual en el pipeline de entrenamiento y predicción.
- **FR-005**: Si la comparación muestra que el modelo con features es inferior, el sistema DEBE mantener el modelo actual sin cambios y reportar el resultado de la comparación.
- **FR-006**: No DEBEN modificarse los endpoints de la API, los tipos de respuesta, ni el frontend. El cambio es exclusivamente en la capa de entrenamiento del modelo ML.
- **FR-007**: El disclaimer de juego responsable (Principio IV) y la procedencia de datos (Principio VI) deben mantenerse sin cambios.

### Key Entities

- **FrankensteinScorer**: Componente que, dado un array de 6 números, devuelve las 9 puntuaciones individuales del engine y la puntuación total. Reutiliza las funciones existentes en `eurodreams/engine/generator.py`.
- **FeatureExtractor**: Componente que construye el feature vector aumentado: features actuales (165) + 9 puntuaciones Frankenstein = ~174 features.
- **ModelComparator**: Componente que entrena dos modelos (con/sin features), ejecuta walk-forward en ambos, y compara métricas para decidir cuál usar.

## Success Criteria

### Measurable Outcomes

- **SC-001**: El modelo con features Frankenstein tiene un mean_hits mayor o igual que el modelo sin features en walk-forward validation (mismos 220 folds, misma semilla).
- **SC-002**: La mejora sobre baseline (mean_hits - baseline_mean_hits) no es inferior a la del modelo actual.
- **SC-003**: El tiempo de entrenamiento no aumenta más de un 10% respecto al actual (~90s total).
- **SC-004**: Los endpoints de la API y el frontend funcionan exactamente igual que antes — cero regresiones visibles para el usuario.
- **SC-005**: Si las features no mejoran el modelo, el sistema sigue usando el modelo actual sin cambios visibles.

## Assumptions

- **RandomForest se mantiene**: No se cambia el algoritmo base. RandomForest con MultiOutputClassifier sigue siendo el modelo. La investigación realizada confirma que es la mejor opción para datasets pequeños y ruidosos (~220 muestras, 40 outputs binarios).
- **9 reglas, no 10**: La puntuación total (score_total) se deriva de las 9 reglas individuales. Se incluyen las 9 reglas como features individuales más el score_total como feature adicional (10 features en total, pero el score_total es combinación lineal de las otras 9 — RandomForest no se ve afectado por multicolinealidad).
- **Walk-forward como métrica**: La validación se hace con walk-forward (no train/test split aleatorio) para evitar look-ahead bias, igual que en la implementación actual.
- **Misma infraestructura**: No se modifican la carga de datos, la persistencia del modelo (.pkl), ni los endpoints REST. El cambio es puramente en `eurodreams/ml/train.py` (construcción de features) y `eurodreams/ml/evaluate.py` (comparación).
- **Sin cambios en el frontend**: El ML Dashboard sigue mostrando los mismos datos. La única diferencia visible puede ser una ligera mejora en las métricas walk-forward.
