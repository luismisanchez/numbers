# Research: Predicción Temporal con ML

## Model Architecture

### Multi-output Binary Classification

**Decision**: Usar `MultiOutputClassifier` con `RandomForestClassifier` como estimador base, produciendo 40 salidas binarias (una por número).

**Rationale**:
- `MultiOutputClassifier` de sklearn entrena internamente un Random Forest por cada output, pero con una sola interfaz de predict_proba()
- Esto permite obtener probabilidades individuales por número ([0.0, 1.0]) directamente
- El `RandomForestClassifier` existente en el proyecto ya tiene las dependencias instaladas
- Alternativa (descartada): 40 `RandomForestClassifier` separados — más verbose, misma complejidad computacional

**Alternatives considered**:
- **Single model with 40 outputs**: `RandomForestRegressor` con 40 targets continuos. Descartado porque necesitamos probabilidades interpretables [0,1], no valores continuos sin rango acotado.
- **Logistic Regression por número**: Más interpretable pero peor rendimiento con datos tabulares pequeños y no lineales.
- **XGBoost/LightGBM**: Requeriría añadir dependencias. No justificado para ~200 samples.

### Feature Engineering

**Decision**: Features derivadas de la secuencia temporal de sorteos.

Features por número (1-40):
- `gap_{n}`: sorteos desde la última aparición del número n (int)
- `freq_10_{n}`: frecuencia en últimos 10 sorteos (float 0.0-1.0)
- `freq_30_{n}`: frecuencia en últimos 30 sorteos (float 0.0-1.0)
- `freq_all_{n}`: frecuencia histórica total (float 0.0-1.0)

Features globales:
- `autocorr_prev`: cuántos números se repiten del sorteo t-1 al t (int 0-6)
- `draw_idx`: índice secuencial del sorteo, normalizado [0, 1]

**Rationale**: Gaps capturan "atraso" estadístico. Frecuencias en ventanas capturan tendencias recientes vs. históricas. Autocorrelación captura la ligera dependencia entre sorteos consecutivos detectada en el análisis (+13 sobre lo esperado para 1 repetición).

**Feature count total**: 40 números × 4 features + 2 globales = 162 features.

### Walk-forward Validation

**Decision**: Para cada sorteo t desde 50 hasta N-1:
- Train: todos los sorteos [0..t-1]
- Predict: sorteo t (features construidas desde [0..t-1])
- Eval: contar cuántos de los 6 números predichos (top-6 por probabilidad) acertaron
- Report: media y desviación de aciertos, comparación con baseline

**Rationale**: Walk-forward evita look-ahead bias (no usamos datos futuros para predecir el pasado). Es el estándar para series temporales financieras.

**Baseline**: Los 6 números más frecuentes en [0..t-1] — simple pero efectivo.

## Technology Choices

### MultiOutputClassifier + RandomForestClassifier

| Aspect | Decision | Rationale |
|--------|----------|-----------|
| Framework | scikit-learn | Ya instalado, usado en `train.py` existente |
| Model wrapper | `MultiOutputClassifier` | API unificada para 40 clasificadores binarios |
| Base estimator | `RandomForestClassifier(n_estimators=100, max_depth=10)` | Mismos hiperparámetros que el regresor existente |
| Probability output | `predict_proba()` → colapsar a vector [p1...p40] | Probabilidades interpretables por número |

### Persistence

| Aspect | Decision | Rationale |
|--------|----------|-----------|
| Format | pickle | Compatible con `persistence.py` existente |
| Version tracking | Atributo `n_draws_` en el modelo | Permite detectar datos nuevos sin leer metadatos externos |
| Path | `backend/eurodreams/models/temporal_model.pkl` | Coexistencia con modelo Frankenstein existente |

## Calibration Data

**Autocorrelación observada en 270 sorteos**:
- 0 repeticiones: 82 (esperado 94) → -12.7% menos de lo esperado bajo independencia
- 1 repetición: 130 (esperado 117) → +11.1% más de lo esperado
- 2 repeticiones: 47 (esperado 49) → dentro de lo esperado
- 3 repeticiones: 10 (esperado 8) → dentro de lo esperado

**Conclusión**: Hay una señal débil pero medible. Se espera ~1.3 aciertos de media vs ~1.0 del azar puro. El baseline de frecuencia histórica da ~1.0-1.2 aciertos. El modelo temporal debería obtener ~1.3-1.5.

**Gaps extremos actuales**: N25 (18 gaps), N15 (17 gaps) — candidatos a regresión a la media.
