# Feature Specification: FastAPI Sidecar API

**Feature Branch**: `005-fastapi-sidecar-api`
**Created**: 2026-06-05
**Status**: Draft
**Input**: User description: "FastAPI sidecar para exponer predicciones ML al frontend Next.js"

## Clarifications

### Session 2026-06-05

- Q: ¿Cuándo se carga el modelo exactamente? → A: Carga bajo demanda. El servidor arranca en <1s y el modelo se entrena la primera vez que alguien llama a `/predict`. Si el modelo .pkl ya existe, se carga rápido en el primer predict.
- Q: ¿Comportamiento durante el primer entrenamiento? → A: Híbrido con 202 Accepted. El endpoint devuelve 202 inmediatamente con header `Location: /api/py/training/status`. El frontend hace polling a ese endpoint para obtener el progreso y, al finalizar, la predicción.

## User Scenarios & Testing

### User Story 1 - Exponer predicción temporal por API REST (Priority: P1)

Un desarrollador frontend (o el propio frontend Next.js) quiere obtener la predicción temporal de la combinación más probable para el próximo sorteo mediante una llamada HTTP REST, sin tener que ejecutar el CLI Python.

**Why this priority**: Es la funcionalidad core — habilita la integración frontend-backend que permite a la web consumir el motor ML sin depender del CLI.

**Independent Test**: El servidor FastAPI responde a `GET /api/py/predict?method=temporal` con un JSON que contiene 6 números, confianzas, Número Sueño, y métricas de validación walk-forward. Tiempo de respuesta < 1 segundo si el modelo ya está cacheado.

**Acceptance Scenarios**:

1. **Given** el servidor FastAPI está corriendo y el modelo ML ya ha sido entrenado previamente, **When** un cliente HTTP hace `GET /api/py/predict?method=temporal&top=1`, **Then** la respuesta JSON contiene: `prediction` (array con 6 números + confianzas), `dream` (número sueño + confianza), y `report` (métricas walk-forward: mean_hits, baseline_mean_hits, improvement, mae, dist_distance).

2. **Given** el servidor FastAPI está corriendo por primera vez (sin modelo cacheado), **When** un cliente hace `GET /api/py/predict?method=temporal`, **Then** el servidor entrena el modelo automáticamente (incluyendo walk-forward), cachea el resultado, y devuelve la predicción. El tiempo de respuesta puede ser de hasta 2 minutos en esta primera ejecución.

3. **Given** el servidor FastAPI ha sido iniciado, **When** un cliente hace `GET /api/py/health`, **Then** la respuesta es `{"status": "healthy", "model_cached": true/false}` indicando si el modelo está listo.

---

### User Story 2 - Exponer métodos adicionales del backend (Priority: P2)

El frontend quiere acceder a otras funcionalidades del backend Python sin tener que replicar lógica.

**Why this priority**: Complementa la integración permitiendo que el frontend acceda a estadísticas y predicción clásica (Frankenstein) desde el mismo servicio.

**Independent Test**: Los endpoints `GET /api/py/predict?method=engine`, `GET /api/py/stats`, y `GET /api/py/provenance` devuelven JSON correctamente formateados.

**Acceptance Scenarios**:

1. **Given** el servidor FastAPI está corriendo, **When** un cliente hace `GET /api/py/predict?method=engine`, **Then** la respuesta contiene una combinación generada por el motor Frankenstein con su puntuación (X/42).

2. **Given** el servidor FastAPI está corriendo, **When** un cliente hace `GET /api/py/stats`, **Then** la respuesta contiene estadísticas resumidas de los datos históricos (total_draws, date_range, hot_numbers, cold_numbers, dream_frequencies).

3. **Given** el servidor FastAPI está corriendo, **When** un cliente hace `GET /api/py/provenance`, **Then** la respuesta contiene información de proveniencia de los datos (source_url, retrieved_at, parser_version).

---

### Edge Cases

- ¿Qué ocurre si la base de datos SQLite no existe? El endpoint devuelve un error 503 con mensaje claro indicando que se ejecute `uv run eurodreams load` primero.
- ¿Qué ocurre si el modelo no está entrenado (primera vez o datos nuevos)? El endpoint `/predict` devuelve 202 Accepted con header `Location: /api/py/training/status`. El frontend debe hacer polling a esa URL para obtener el progreso y el resultado final.
- ¿Qué ocurre si el entrenamiento falla? El endpoint `/api/py/training/status` devuelve `{"status": "error", "detail": "mensaje"}` con código 500.
- ¿Qué formato tiene la respuesta de `/api/py/training/status`? Devuelve `{"status": "training", "progress": 45, "total": 220}` durante el entrenamiento, y `{"status": "complete", "result": {...}}` al finalizar.

## Requirements

### Functional Requirements

- **FR-001**: System MUST proporcionar un servidor HTTP que exponga los resultados del backend Python ML mediante endpoints REST.
- **FR-002**: System MUST exponer un endpoint `GET /api/py/predict?method=temporal` que devuelva la predicción temporal (6 números + confianzas + Número Sueño + métricas walk-forward).
- **FR-003**: System MUST exponer un endpoint `GET /api/py/predict?method=engine` que devuelva una predicción del motor Frankenstein clásico.
- **FR-004**: System MUST exponer un endpoint `GET /api/py/predict?method=temporal&top=N` que devuelva N combinaciones alternativas ordenadas por confianza.
- **FR-005**: System MUST exponer un endpoint `GET /api/py/health` que indique el estado del servidor y si el modelo está cacheado.
- **FR-006**: System MUST exponer un endpoint `GET /api/py/stats` que devuelva estadísticas resumidas de los datos históricos.
- **FR-007**: System MUST exponer un endpoint `GET /api/py/provenance` que devuelva información de proveniencia de los datos.
- **FR-008 (Constitution)**: System MUST incluir el disclaimer obligatorio sobre aleatoriedad y juego responsable en los resultados de predicción (Principio IV).
- **FR-009**: System MUST cargar y mantener el modelo ML en memoria para servir predicciones rápidas (< 1s) en requests subsiguientes.
- **FR-010**: System MUST detectar automáticamente si hay nuevos datos en la base de datos y reentrenar el modelo antes de la siguiente predicción.
- **FR-011**: System MUST configurar CORS para permitir requests desde el frontend Next.js en desarrollo (`localhost:3000`) y producción.
- **FR-012**: System MUST exponer un endpoint `GET /api/py/training/status` que devuelva el progreso del entrenamiento actual (`{"status": "training", "progress": N, "total": M}`) o el resultado final (`{"status": "complete", "result": {...}}`).

### Key Entities

- **MLService**: Servicio que encapsula la carga del modelo, la lógica de predicción, y la detección de datos nuevos. Se inicializa al arrancar el servidor.
- **PredictionResponse**: Respuesta JSON que contiene la combinación predicha, confianzas, Número Sueño, métricas de validación, disclaimer, y proveniencia.
- **HealthResponse**: Respuesta JSON con estado del servidor y del modelo.

## Success Criteria

### Measurable Outcomes

- **SC-001**: El endpoint `GET /api/py/predict?method=temporal` responde en menos de 1 segundo cuando el modelo ya está cacheado en memoria.
- **SC-002**: El servidor FastAPI arranca y está listo para recibir requests en menos de 1 segundo. El modelo se carga bajo demanda en el primer `/predict`.
- **SC-003**: Los 6 endpoints definidos (predict, predict/engine, health, stats, provenance, training/status) responden correctamente verificables con `curl`.
- **SC-004**: Un usuario frontend puede obtener una predicción desde el navegador llamando a `/api/py/predict` sin errores CORS.

## Assumptions

- **Scope boundary**: Esta feature se limita al backend FastAPI sidecar y su configuración de integración con Next.js (rewrites). No incluye nuevos componentes de interfaz de usuario en el frontend.
- **Modelo pre-existente**: Se asume que el modelo temporal ha sido entrenado al menos una vez mediante `uv run eurodreams predict --method temporal`. Si no existe, el servidor lo entrena automáticamente en el primer request (lento) o en startup si se configura.
- **Carga inicial**: El modelo se carga bajo demanda en el primer request a `/predict`. Si el archivo `.pkl` ya existe (entrenado previamente), la carga es rápida (<1s). Si no existe, se entrena automáticamente (~84s). El servidor arranca instantáneamente sin esperar al modelo.
- **Proceso sidecar**: FastAPI corre como un proceso separado de Next.js pero en el mismo servidor. La comunicación es mediante HTTP loopback (`localhost:8000`).
- **Rewrite de Next.js**: Next.js redirige `/api/py/*` a FastAPI mediante config `next.config.ts` rewrites. Esto evita problemas CORS en desarrollo y producción.
- **Sin autenticación**: No se requiere autenticación para los endpoints — es una herramienta local/educativa. Si se necesita en el futuro, se añade como mejora separada.
- **Sin base de datos adicional**: FastAPI lee de la misma SQLite que el CLI Python. No hay estado duplicado.
- **Formato de respuesta**: Todas las respuestas son JSON. Los errores siguen el formato `{"detail": "mensaje"}` (estándar FastAPI).
- **Puerto**: FastAPI corre en puerto 8000 por defecto. Configurable mediante variable de entorno.
- **Documentación automática**: FastAPI genera documentación OpenAPI en `/docs` y `/redoc` automáticamente.
