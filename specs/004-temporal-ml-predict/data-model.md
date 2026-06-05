# Data Model: Predicción Temporal con ML

## Core Entities

### TemporalFeatures
Features derivadas de la secuencia temporal de sorteos para un punto en el tiempo `t`.

| Field | Type | Range | Description |
|-------|------|-------|-------------|
| `gaps` | int[40] | 0..N | Sorteos desde la última aparición de cada número (1-40) |
| `freq_recent_10` | float[40] | 0.0-1.0 | Frecuencia de cada número en últimos 10 sorteos |
| `freq_recent_30` | float[40] | 0.0-1.0 | Frecuencia de cada número en últimos 30 sorteos |
| `freq_all` | float[40] | 0.0-1.0 | Frecuencia histórica total de cada número |
| `autocorr_prev` | int | 0-6 | Números que se repiten del sorteo t-1 al t |
| `draw_idx` | float | 0.0-1.0 | Índice secuencial del sorteo normalizado |

**Identity**: Cada instancia de TemporalFeatures está asociada a un sorteo específico `t` y se usa para predecir el sorteo `t+1`.

**Validation**: Ningún gap puede ser negativo. Frecuencias deben estar en [0.0, 1.0].

### TemporalPredictionModel
Modelo ML entrenado para predicción temporal, persistido en disco.

| Field | Type | Description |
|-------|------|-------------|
| `model` | MultiOutputClassifier | El modelo sklearn entrenado (40 clasificadores binarios) |
| `n_draws_` | int | Número de sorteos con los que se entrenó (para detección de datos nuevos) |
| `n_features_` | int | Número de features (162 = 40×4 + 2) |
| `classes_` | list | Las 2 clases por clasificador [0, 1] |

**Lifecycle**:
1. **Created**: Cuando se ejecuta `predict` sin modelo existente (cold start)
2. **Recycled**: Cuando se ejecuta `predict` y `n_draws_` DB > `n_draws_` modelo guardado
3. **Loaded**: Cuando se ejecuta `predict` y los datos no han cambiado

### PredictedCombination
Resultado de la predicción para el próximo sorteo.

| Field | Type | Range | Description |
|-------|------|-------|-------------|
| `numbers` | int[6] | 1-40 | Los 6 números predichos, ordenados ascendentemente |
| `confidence` | float[6] | 0.0-1.0 | Probabilidad estimada de cada número (del modelo `predict_proba`) |
| `dream` | int | 1-5 | Número Sueño predicho |
| `dream_confidence` | float | 0.0-1.0 | Confianza del Número Sueño |
| `method` | str | "temporal" o "engine" | Método usado para la predicción |
| `total_score` | int | 0-42 | Puntuación Frankenstein de la combinación (para método engine) |

### WalkForwardReport
Resultado de la validación walk-forward sobre todos los sorteos históricos.

| Field | Type | Description |
|-------|------|-------------|
| `n_draws` | int | Número de sorteos evaluados |
| `hits_per_draw` | list[int] | Aciertos por sorteo (0-6) |
| `mean_hits` | float | Media de aciertos por sorteo |
| `std_hits` | float | Desviación estándar de aciertos |
| `baseline_mean_hits` | float | Media de aciertos del baseline de frecuencia histórica |
| `improvement` | float | `mean_hits - baseline_mean_hits` |
| `score_distribution` | dict | Distribución de frecuencias de aciertos (0 aciertos, 1 acierto, etc.) |

## State Transitions

### Prediction Flow
```
[SQLite DB] → [build_temporal_features(t)] → [model.predict(features)]
                                                   ↓
                      [top-6 numbers by probability] → [PredictedCombination]
                      [dream prediction]          ↗
```

### Walk-forward Validation Flow
```
for t = 50 to N-1:
  train_df = draws[0:t]
  test_features = build_temporal_features(t)
  model.fit(train_df)
  prediction = model.predict(test_features)
  actual = draws[t].numbers
  hits = count_matches(prediction, actual)
  → WalkForwardReport
```

## Relationships

```
TemporalFeatures 1──1 TemporalPredictionModel  (features alimentan al modelo)
TemporalPredictionModel 1──N PredictedCombination (un modelo produce muchas predicciones)
WalkForwardReport 1──N PredictedCombination     (un reporte agrega muchas predicciones)
HistoricalDraw 1──N TemporalFeatures             (cada sorteo genera un conjunto de features)
```
