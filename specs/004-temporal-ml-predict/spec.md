# Feature Specification: Predicción Temporal con ML

**Feature Branch**: `004-temporal-ml-predict`
**Created**: 2026-06-05
**Status**: Draft
**Input**: User description: "Añadir predicción temporal de combinaciones usando ML con walk-forward validation"

## Clarifications

### Session 2026-06-05

- Q: ¿Cuándo se recicla el modelo automáticamente? → A: Cada vez que se ejecuta `predict`, se compara el número de sorteos en DB vs. el modelo guardado. Si hay más sorteos nuevos, se reentrena automáticamente sin preguntar.
- Q: ¿El umbral de SC-002 es un requisito duro o informativo? → A: Umbral configurable vía `--min-improvement` (defecto 0.5). Si no se alcanza, se muestra advertencia pero no se bloquea la predicción.
- Q: ¿Distinción cold start vs. warm start en rendimiento? → A: Sin límite de tiempo. El sistema prioriza precisión sobre velocidad y siempre muestra progreso continuo durante entrenamiento y validación.

## User Scenarios & Testing

### User Story 1 - Predecir la combinación más probable usando ML temporal (Priority: P1)

Un analista (usuario del CLI Python) quiere obtener una predicción de los números más probables para el próximo sorteo, basada en el análisis de secuencias temporales de sorteos históricos. El sistema usa aprendizaje automático entrenado con walk-forward validation para estimar qué números tienen más probabilidad de aparecer.

**Why this priority**: Es la funcionalidad core solicitada — entrega valor inmediato como herramienta educativa de análisis temporal.

**Independent Test**: Ejecutar `uv run eurodreams predict --method temporal` y verificar que devuelve 6 números en [1-40], ordenados ascendentemente, con una puntuación de confianza por número.

**Acceptance Scenarios**:

1. **Given** la base de datos SQLite contiene al menos 100 sorteos históricos, **When** el usuario ejecuta `uv run eurodreams predict --method temporal`, **Then** el sistema muestra 6 números entre 1 y 40 ordenados ascendentemente, cada uno con un nivel de confianza (probabilidad estimada), más el Número Sueño predicho.

2. **Given** la base de datos tiene menos de 50 sorteos, **When** el usuario ejecuta `uv run eurodreams predict --method temporal`, **Then** el sistema muestra un mensaje claro indicando que se necesitan más datos históricos para una predicción fiable.

3. **Given** el modelo entrenado con walk-forward, **When** se evalúa sobre todos los sorteos históricos, **Then** el sistema reporta la tasa de aciertos media (cuántos de los 6 números predichos coinciden con el sorteo real) y la compara contra la línea base de selección por frecuencia histórica.

---

### User Story 2 - Comparar métodos de predicción (Priority: P2)

El analista quiere comparar el método temporal (ML) contra el método clásico (engine Frankenstein) para entender la diferencia entre ambos enfoques.

**Why this priority**: Permite al usuario validar si el método temporal aporta valor sobre el método existente.

**Independent Test**: Ejecutar `uv run eurodreams predict --compare` y mostrar ambas predicciones lado a lado.

**Acceptance Scenarios**:

1. **Given** ambos métodos están disponibles, **When** el usuario ejecuta `uv run eurodreams predict --compare`, **Then** el sistema muestra dos predicciones: una del método temporal (ML) y otra del método engine (Frankenstein), con sus respectivas puntuaciones de confianza.

2. **Given** se ejecuta una validación histórica, **When** se comparan las tasas de acierto de ambos métodos contra todos los sorteos conocidos, **Then** el sistema muestra una tabla comparativa con aciertos promedio, desviación, y rendimiento relativo.

---

### Edge Cases

- ¿Qué ocurre cuando no hay un modelo entrenado previamente? El sistema entrena automáticamente un nuevo modelo con walk-forward antes de predecir.
- ¿Cómo maneja el sistema sorteos con fechas no secuenciales (huecos en el calendario)? Usa el índice de sorteo (orden secuencial) en lugar de fechas reales para garantizar espaciado uniforme.
- ¿Qué pasa si el modelo predice menos de 6 números con alta confianza? Se rellenan con los números de mayor probabilidad entre los restantes.
- ¿Cómo se comporta con solo 1 sorteo disponible? Mensaje claro de datos insuficientes.
- ¿Qué ocurre si la base de datos SQLite no existe? Mensaje indicando que se ejecute `uv run eurodreams load` primero.

## Requirements

### Functional Requirements

- **FR-001**: System MUST provide a `predict` CLI command accessible via `uv run eurodreams predict`.
- **FR-002**: System MUST support at least two prediction methods: `--method temporal` (ML con features temporales) y `--method engine` (generación Frankenstein clásica).
- **FR-003**: System MUST train a multi-output model que prediga la probabilidad de cada número [1-40] para el próximo sorteo, usando features basadas en secuencias temporales de sorteos anteriores.
- **FR-004**: System MUST implement walk-forward validation: para cada sorteo histórico t, el modelo se entrena con los sorteos [0..t-1] y predice el sorteo t.
- **FR-005**: System MUST report, tras la validación walk-forward, la tasa de aciertos media (cuántos de los 6 números predichos coinciden) y la desviación estándar.
- **FR-006**: System MUST comparar la precisión del método temporal contra al menos una línea base: selección por frecuencia histórica (los 6 números más frecuentes).
- **FR-007**: System MUST mostrar el nivel de confianza individual de cada número predicho (probabilidad estimada por el modelo).
- **FR-008 (Constitution)**: System MUST incluir el disclaimer obligatorio sobre aleatoriedad y juego responsable en la salida del comando predict (Principio IV).
- **FR-009 (Constitution)**: System MUST documentar la proveniencia de los datos usados para el entrenamiento (Principio VI).
- **FR-010 (Constitution)**: System MUST usar validación formal con train/test split temporal y reportar MAE/distancia de distribución como parte de la validación (Principio V).
- **FR-011**: System MUST incluir la opción `--top N` para especificar cuántas combinaciones alternativas mostrar (por defecto 1).
- **FR-012**: System MUST generar y mostrar un Número Sueño (1-5) junto con la combinación predicha.
- **FR-013**: System MUST persistir el modelo entrenado temporal para reutilización en ejecuciones posteriores. En cada ejecución de `predict`, el sistema MUST comparar el número de sorteos en DB contra el guardado en el modelo. Si hay sorteos adicionales, MUST reentrenar automáticamente antes de predecir.
- **FR-014**: System MUST mostrar progreso continuo durante el entrenamiento walk-forward (porcentaje completado, iteración actual / total) para que el usuario sepa que el sistema está trabajando.

### Key Entities

- **PredictedCombination**: 6 números (1-40) ordenados ascendentemente + Número Sueño (1-5), resultado de la predicción. Incluye nivel de confianza por número y puntuación global.
- **TemporalFeatures**: Conjunto de features derivadas de la secuencia temporal de sorteos históricos: gaps, frecuencias recientes, autocorrelación, tendencias por número.
- **WalkForwardReport**: Resultado de la validación temporal: tasas de acierto por sorteo, media y desviación, comparación con líneas base.

## Success Criteria

### Measurable Outcomes

- **SC-001**: El sistema predice 6 números + 1 Número Sueño. Durante el entrenamiento (cold start o reentrenamiento), el sistema muestra progreso continuo. No hay límite de tiempo — se prioriza precisión sobre velocidad.
- **SC-002**: El sistema reporta la tasa de aciertos del método temporal y la compara contra la línea base de frecuencia histórica. Incluye flag `--min-improvement` (defecto 0.5). Si no se alcanza el umbral, se muestra advertencia pero se entrega la predicción igualmente.
- **SC-003**: El walk-forward validation se completa sobre el 100% de los sorteos disponibles desde el sorteo 50 hasta el penúltimo (N-1), entrenando cada iteración con todos los sorteos anteriores. Mínimo requerido: 50 sorteos en total.
- **SC-004**: Los resultados de predicción incluyen siempre el disclaimer de responsabilidad sobre aleatoriedad del juego.
- **SC-005**: Un usuario nuevo puede ejecutar `uv run eurodreams predict --method temporal` sin configuración previa y obtener una predicción en el primer intento (entrenamiento automático).

## Assumptions

- **Scope boundary**: Esta feature se limita al CLI Python (`uv run eurodreams predict`). No incluye integración con el frontend JS.
- **Existing data pipeline**: Se asume que el usuario ha ejecutado `uv run eurodreams load` previamente y la base de datos SQLite contiene los sorteos históricos. Si no, el comando `predict` lo indicará.
- **Mínimo de datos**: Se requiere un mínimo de 50 sorteos históricos para que la predicción temporal tenga sentido estadístico. Con menos datos, el sistema informará que los datos son insuficientes.
- **Modelo base**: El modelo multi-output usará Random Forest (ya disponible en el ecosistema sklearn del proyecto). El target son 40 salidas binarias (número aparece / no aparece en el sorteo siguiente).
- **Suficiencia de 270 sorteos**: Se asume que 270 puntos de datos (con ventanas temporales deslizantes que generan ~200 muestras de entrenamiento) son suficientes para detectar señales estadísticas débiles en un contexto educativo. No se busca precisión predictiva comercial.
- **Línea base conservadora**: La línea base de frecuencia histórica (seleccionar los 6 números más frecuentes) es un punto de comparación razonable, no un objetivo a superar necesariamente.
- **No predicción de premios**: Esta herramienta es educativa. No predice resultados de sorteos futuros con precisión útil para apuestas.
- **Formatos de fecha**: Los sorteos usan formato DD/MM/YYYY. El sistema debe parsearlos correctamente para establecer el orden cronológico.
- **Estimación de aciertos**: Basado en el análisis de autocorrelación de los datos actuales (~1.3 repeticiones de media vs ~1.0 esperado), se espera que el modelo temporal obtenga alrededor de 1-2 aciertos por sorteo de media (frente a ~0.8 del azar puro).
