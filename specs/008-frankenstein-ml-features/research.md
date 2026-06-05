# Research: Frankenstein ML Features

**Phase**: 0 — Outline & Research
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Decisions

### Which scores to include as features

- **Decision**: Las 9 puntuaciones individuales (score_por_regla) + score_total
- **Rationale**: El motor Frankenstein tiene 9 reglas con pesos ×1/×2/×3. Cada regla captura un aspecto estructural diferente del sorteo (suma, paridad, décadas, terminaciones, filas, columnas, consecutividad, gaps, vecinos). Incluir todas permite que el RandomForest aprenda qué reglas son más predictivas. El score_total se incluye como feature adicional aunque sea combinación lineal — RandomForest no se ve afectado por multicolinealidad.
- **Alternatives considered**: Solo el score_total (pierde granularidad), solo las reglas con peso ×3 (pierde información de reglas menos frecuentes pero quizás más informativas).

### How to compute scores for historical draws

- **Decision**: Usar `score_combo()` del engine existente para cada sorteo histórico
- **Rationale**: `score_combo(combo)` devuelve un `dict` con las puntuaciones individuales y la estructura de `RuleScore`. Se llama una vez por sorteo durante la construcción del feature vector. El engine ya está probado contra 270 sorteos.
- **Reference**: `eurodreams/engine/generator.py` → función `score_combo`

### How to handle the comparison (con/sin features)

- **Decision**: Un solo `train_temporal_model()` que acepte un flag `use_frankenstein_features=True/False`. La función `_build_temporal_training_data()` condiciona qué features incluye. El `ModelComparator` (o la propia lógica en `evaluate.py`) entrena ambos modelos secuencialmente y compara walk-forward.
- **Rationale**: Mantener un único pipeline de entrenamiento evita duplicación de código. El flag permite cambiar fácilmente entre modos.
- **Alternatives considered**: Dos funciones separadas (duplicación), un segundo modelo en paralelo (innecesario).

### Threshold for "superior"

- **Decision**: Si `mean_hits_con_features > mean_hits_sin_features` (misma semilla), se despliega el nuevo modelo. Si es menor o igual, se mantiene el actual.
- **Rationale**: Con la misma semilla aleatoria, la comparación es determinista. No se necesita test estadístico porque los folds son idénticos. Si la diferencia es 0 (empate), se prefiere el modelo sin features (más simple).

### Where to add the new features in the vector

- **Decision**: Al final del feature vector existente (después de las 4 categorías: gaps, freq_recent_10, freq_recent_30, freq_all, y las globales)
- **Rationale**: El orden de features no afecta a RandomForest. Añadirlas al final es simple y no requiere reindexar las existentes.

## Dependencies

No se requieren nuevas dependencias Python. Todo el código reutiliza funciones existentes del engine.

## Constraints

- `score_combo()` necesita 6 números + Número Sueño → calcular para cada sorteo histórico (270 × 9 reglas = ~2430 llamadas a funciones internas, negligible en tiempo)
- El feature vector pasa de ~165 a ~174 dimensiones
- El modelo guardado (.pkl) actual no es compatible con el nuevo feature vector → se requiere reentrenar desde cero (ya ocurre automáticamente al detectar que el .pkl se borró)
