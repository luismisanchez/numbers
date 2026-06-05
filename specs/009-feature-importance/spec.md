# Feature Specification: Feature Importance Explorer

**Feature Branch**: `009-feature-importance`  
**Created**: 2026-06-05  
**Status**: Draft  
**Input**: User selection: "Opción C: Explorador de importancia de features — endpoint /api/py/feature-importance + gráfico en el dashboard"

## User Scenarios & Testing

### User Story 1 - Ver qué features usa el modelo ML para predecir (Priority: P1)

Un analista (el usuario) quiere entender qué información utiliza realmente el modelo Random Forest para tomar sus decisiones de predicción. Quiere ver, ordenadas por importancia, las features más influyentes: gaps, frecuencias recientes, frecuencias totales, autocorrelación, y si aplica, las puntuaciones Frankenstein.

**Why this priority**: La transparencia del modelo es esencial para confiar en sus predicciones. Ver que "gaps de los números 10-20" tienen alta importancia (o que "autocorrelación" es irrelevante) ayuda a entender si el modelo está aprendiendo patrones reales o ruido.

**Independent Test**: Navegar a `/ml-dashboard` y ver un gráfico de barras con las top 15 features ordenadas por importancia. Cada barra muestra el nombre de la feature y su peso relativo.

**Acceptance Scenarios**:

1. **Given** el modelo está cacheado, **When** se navega a `/ml-dashboard`, **Then** bajo las métricas walk-forward se ve un gráfico de barras horizontales con las top 15 features más importantes del modelo.

2. **Given** el modelo está cacheado, **When** se llama a `GET /api/py/feature-importance`, **Then** devuelve un JSON con un array de objetos (feature_name, importance) ordenados por importancia descendente, más metadatos (n_features_total, modelo_usado).

3. **Given** las features están ordenadas por importancia, **When** se muestran en el gráfico, **Then** las barras usan colores consistentes por categoría: azul para gaps, verde para frecuencias, naranja para autocorrelación/índice, rosa para Frankenstein.

---

### Edge Cases

- **Modelo no cacheado**: Si el modelo no está entrenado, el endpoint devuelve 202 igual que /predict (con un mensaje "Modelo en entrenamiento").
- **40 árboles con importancia dispar**: El MultiOutputClassifier tiene 40 estimadores independientes (uno por número). Las importancias se agregan promediando. Si un número tiene ruido, su importancia individual no domina el promedio.
- **Frankenstein features ausentes**: Si el modelo se entrenó sin Frankenstein (baseline ganó la comparación), solo se muestran las 165 features base. El gráfico se adapta automáticamente.
- **Modelo antiguo (antes de feature 008)**: El modelo guardado puede no tener el atributo `feature_importances_` accesible desde el wrapper. Se maneja con try/except y se reporta error.

## Requirements

### Functional Requirements

- **FR-001**: El sistema DEBE exponer un endpoint `GET /api/py/feature-importance` que devuelva las importancias de features del modelo temporal cacheado, ordenadas de mayor a menor.
- **FR-002**: La respuesta DEBE incluir: lista de objetos con feature_name (string) e importance (float 0-1), total de features, y nombre del modelo usado ("baseline" o "frankenstein").
- **FR-003**: Para modelos MultiOutputClassifier (40 estimadores), la importancia de cada feature DEBE ser el promedio de las importancias de los 40 árboles individuales.
- **FR-004**: El ML Dashboard DEBE mostrar un gráfico de barras horizontales con las top 15 features, usando colores por categoría (gaps, frecuencias, autocorrelación/draw_idx, Frankenstein).
- **FR-005**: El gráfico DEBE estar etiquetado: nombre de la feature a la izquierda, barra proporcional, valor numérico al final.
- **FR-006**: Si el modelo no está entrenado, el endpoint DEBE devolver 202 con estado "training" y el frontend DEBE mostrar un placeholder de carga.
- **FR-007**: No DEBEN modificarse los endpoints existentes ni el formato de respuesta de /predict, /stats, etc.

### Key Entities

- **FeatureImportanceResponse**: Esquema Pydantic para la respuesta del endpoint. Contiene `features: list[FeatureImportanceItem]`, `n_features: int`, `model_type: str`, `n_estimators: int`.
- **FeatureImportanceItem**: Objeto con `feature_name: str`, `importance: float`, `category: str` (gaps, freq, meta, frankenstein).
- **FeatureImportanceChart**: Componente React en el ML Dashboard que renderiza las barras horizontales usando divs de Tailwind (sin librería de gráficos adicional — mantiene chart.js para otros usos pero este gráfico se hace con CSS puro para simplicidad).

## Success Criteria

- **SC-001**: El endpoint responde en menos de 100ms (solo lectura del modelo cacheado, sin cómputo).
- **SC-002**: Las importancias mostradas suman aproximadamente 1.0 (normalización de sklearn).
- **SC-003**: El gráfico se renderiza en menos de 500ms desde que llegan los datos.
- **SC-004**: Las categorías de color son consistentes entre llamadas (misma feature = mismo color).
- **SC-005**: La interfaz existente (boleto, métricas, stats, provenance) no se modifica — el gráfico se añade como una sección más al final del panel de métricas.

## Assumptions

- **Feature names**: Se usa un naming estándar: `gap_01..gap_40`, `freq10_01..freq10_40`, `freq30_01..freq30_40`, `freq_all_01..freq_all_40`, `autocorr`, `draw_idx`, `score_sum`... (solo si aplica).
- **Agregación**: El MultiOutputClassifier tiene 40 estimadores (uno por número). La importancia de cada feature es el promedio simple de los 40 valores de `feature_importances_`.
- **Top 15**: Mostrar más de 15 features satura visualmente. El endpoint devuelve todas, el frontend muestra las top 15.
- **Sin nueva librería**: El gráfico de barras se implementa con divs + Tailwind (barras horizontales con altura fija, ancho proporcional, color por categoría). Es más simple que añadir una dependencia de gráficos nueva.
- **Categorización**: Las features se categorizan por prefijo: `gap_` → "gaps", `freq10_/freq30_/freq_all_` → "frecuencias", `autocorr/draw_idx` → "meta", `score_` → "frankenstein".
- **Colores**: gaps=#60a5fa (blue-400), frecuencias=#34d399 (emerald-400), meta=#fbbf24 (amber-400), frankenstein=#f472b6 (pink-400).
