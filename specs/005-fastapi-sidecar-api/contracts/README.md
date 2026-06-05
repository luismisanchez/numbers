# Contracts: FastAPI Sidecar API

## REST API Interface

Base URL: `http://localhost:8000` (desarrollo) o `/api/py/` (via Next.js rewrite)

### GET /api/py/predict

Predice la combinación más probable para el próximo sorteo.

**Query Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `method` | string | `"temporal"` | `"temporal"` o `"engine"` |
| `top` | int | `1` | Número de combinaciones alternativas a devolver |

**Response Codes**:

| Code | When |
|------|------|
| `200` | Modelo cacheado en memoria. Respuesta inmediata (<1s) |
| `202` | Modelo no entrenado o datos nuevos. Location header apunta a `/api/py/training/status` |
| `503` | Base de datos SQLite no encontrada. Ejecutar `uv run eurodreams load` primero |

**Success Response (200)**:
```json
{
  "prediction": [
    {
      "numbers": [10, 16, 17, 23, 26, 35],
      "confidence": [0.33, 0.52, 0.46, 0.43, 0.39, 0.34]
    }
  ],
  "dream": {"number": 1, "confidence": 0.226},
  "report": {
    "mean_hits": 0.93,
    "std_hits": 0.87,
    "baseline_mean_hits": 0.95,
    "improvement": -0.02,
    "mae": 11.12,
    "dist_distance": 0.5,
    "n_draws": 220
  },
  "provenance": {
    "source_url": "https://docs.google.com/...",
    "retrieved_at": "2026-06-05T15:24:49Z",
    "parser_version": "0.1.0"
  },
  "disclaimer": "Esta herramienta es educativa. La lotería es un juego de azar. No predice resultados futuros con precisión útil para apuestas."
}
```

### GET /api/py/training/status

Polling endpoint para obtener el progreso del entrenamiento asíncrono.

**During training**:
```json
{"status": "training", "progress": 45, "total": 220}
```

**On completion**:
```json
{"status": "complete", "result": { ... PredictionResponse ... }}
```

**On error**:
```json
{"status": "error", "detail": "Error detallado"}
```

### GET /api/py/health

Health check del servidor.

```json
{
  "status": "healthy",
  "model_cached": true,
  "draws": 270,
  "training_status": "idle"
}
```

### GET /api/py/stats

Estadísticas resumidas de los datos históricos.

```json
{
  "total_draws": 270,
  "date_range": {"first": "1/01/2024", "last": "9/12/2024"},
  "hot_numbers": [{"number": 23, "count": 53, "pct": 19.6}, ...],
  "cold_numbers": [{"number": 36, "count": 27, "pct": 10.0}, ...],
  "dream_frequencies": [{"dream": 1, "count": 61, "pct": 22.6}, ...]
}
```

### GET /api/py/provenance

Proveniencia de los datos históricos.

```json
{
  "source_url": "https://docs.google.com/...",
  "retrieved_at": "2026-06-05T15:24:49Z",
  "parser_version": "0.1.0"
}
```

## Python Library Interface

### MLService (backend/api/service.py)

```python
class MLService:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self._model = None
        self._report = None
        self.training_state = {"status": "idle", "progress": 0, "total": 0}
        self._lock = threading.Lock()

    def get_or_train_model(self):
        """Load model from cache or start async training."""

    def predict(self, method="temporal", top_n=1):
        """Run prediction using cached model."""

    def get_training_status(self):
        """Return current training state."""

    def get_stats(self):
        """Return summary statistics."""

    def get_provenance(self):
        """Return data provenance info."""
```
