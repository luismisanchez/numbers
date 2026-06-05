# Data Model: FastAPI Sidecar API

## Core Entities

### MLService
Servicio singleton que encapsula el modelo ML, su carga bajo demanda, y la detección de datos nuevos.

| Field | Type | Description |
|-------|------|-------------|
| `model` | MultiOutputClassifier | Modelo entrenado (cargado bajo demanda, None antes del primer predict) |
| `model_path` | str | Ruta al archivo .pkl del modelo |
| `report` | WalkForwardReport | Reporte walk-forward cacheado |
| `training_state` | dict | Estado del entrenamiento actual: status, progress, total, result |
| `lock` | threading.Lock | Protege el acceso concurrente al modelo y estado de entrenamiento |

**Lifecycle**:
1. **Init**: `model = None`, `report = None`, `training_state = {"status": "idle"}`
2. **First predict**: Si .pkl existe, `load_model()` (<1s). Si no, inicia training en thread separado.
3. **Subsequent predict**: Si `model` está en memoria, predict directo (<1s). Si hay draws nuevos, inicia retrain.
4. **Retrain**: Similar al primer predict pero preserva el modelo anterior hasta que el nuevo esté listo.

### PredictionResponse
Estructura de la respuesta JSON del endpoint `/predict`.

| Field | Type | Description |
|-------|------|-------------|
| `prediction` | list[dict] | Lista de combinaciones predichas (6 números + confianzas) |
| `dream` | dict | Número Sueño + confianza |
| `report` | WalkForwardReport | Métricas walk-forward (serializadas como dict) |
| `provenance` | dict | Información de proveniencia de datos |
| `disclaimer` | str | Mensaje de responsabilidad (Principio IV) |

### TrainingState
Estado del entrenamiento asíncrono, accesible via `/training/status`.

| Field | Type | Values |
|-------|------|--------|
| `status` | str | `"idle"`, `"training"`, `"complete"`, `"error"` |
| `progress` | int | Iteraciones completadas (0 a total) |
| `total` | int | Iteraciones totales |
| `result` | dict | PredictionResponse (solo cuando status="complete") |
| `error` | str | Mensaje de error (solo cuando status="error") |

## State Transitions

### Prediction Flow (modelo cacheado)
```
[GET /predict] → MLService.load_model_if_needed() → model.predict() → PredictionResponse
                        │
                  exists? → NO → start_training_thread() → 202 + Location
                        │
                  exists? → YES → cached response < 1s
```

### Training Lifecycle
```
idle → training (thread) → complete (result ready)
  ↑                          │
  └──── error ───────────────┘
```

## Relationships

```
MLService 1──1 MultiOutputClassifier  (servicio → modelo ML)
MLService 1──1 WalkForwardReport      (servicio → métricas cacheadas)
TrainingState 1──1 MLService          (estado de entrenamiento ligado al servicio)
PredictionResponse 1──1 MLService     (respuesta generada por el servicio)
```
