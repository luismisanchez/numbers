# Research: FastAPI Sidecar API

## Architecture Decision

### Sidecar Pattern vs Alternatives

**Decision**: FastAPI sidecar en el mismo servidor que Next.js.

**Rationale**:
- El modelo ML ya existe en Python (scikit-learn). FastAPI lo ejecuta in-process sin overhead de serialización ni subprocess.
- El modelo cacheado en memoria responde en <1s. Un subprocess desde Node.js cargaría el modelo cada vez (~4s).
- Next.js rewrites resuelven CORS automáticamente (mismo origen para el navegador).
- Separación de responsabilidades: equipo frontend (Next.js) y ML (Python) pueden trabajar independientemente.

**Alternatives considered**:
- **Subprocess desde Next.js API route**: Cada request spawnearía un proceso Python. Sin caché de modelo. Frágil.
- **Vercel Serverless Python**: Timeout de 10-60s insuficiente para walk-forward (~84s). Sin estado compartido entre requests.
- **Microservicio en cloud separado**: Overhead operativo excesivo para proyecto educativo (Docker, CI/CD, dominio).
- **Todo en Next.js (TypeScript)**: Requeriría reimplementar scikit-learn en JS. Inviable.

### Async Training Pattern (202 Accepted + Polling)

**Decision**: Endpoint `GET /api/py/predict` devuelve 202 Accepted con `Location: /api/py/training/status` cuando el modelo necesita entrenarse. El frontend hace polling.

**Rationale**:
- Entrenamiento + walk-forward toma ~84s. Una conexión HTTP bloqueante de 84s es mala práctica.
- El endpoint `/training/status` permite mostrar barra de progreso en el frontend (clarificación Q2).
- Patrón REST estándar para tareas asíncronas largas.

**Alternatives considered**:
- **Bloqueante (esperar 84s)**: Simple pero mala UX. Timeout de conexión HTTP puede saltar.
- **WebSocket**: Overkill para un evento único de entrenamiento.
- **Server-Sent Events**: Funcionaría pero requiere más lógica en frontend.

## Technology Choices

| Aspect | Decision | Rationale |
|--------|----------|-----------|
| Framework | FastAPI | Async-first, Pydantic validation, OpenAPI automático |
| Server | Uvicorn | Estándar para FastAPI, rendimiento excelente |
| Validation | Pydantic v2 | Integrado en FastAPI, tipado automático |
| Testing | pytest + httpx.AsyncClient | Testea endpoints reales sin servidor |
| CORS | fastapi.middleware.cors | Configuración explícita de orígenes permitidos |
| Training state | Variable en memoria (dict) | Simple, suficiente para single-user. Thread-safe con Lock |
| Model path | `backend/eurodreams/models/temporal_model.pkl` | Reutiliza modelo existente del CLI |
| Puerto | 8000 (configurable vía PORT env) | No conflictivo con Next.js (3000) |

## Endpoint Design

| Endpoint | Método | Query Params | Response (éxito) | Response (espera) |
|----------|--------|-------------|-------------------|-------------------|
| `/api/py/predict` | GET | method, top | 200 + PredictionResponse | 202 + Location header |
| `/api/py/training/status` | GET | — | `{status, progress, total}` o `{status: "complete", result}` | — |
| `/api/py/health` | GET | — | `{status, model_cached, draws}` | — |
| `/api/py/stats` | GET | — | `{total_draws, date_range, hot, cold, dreams}` | — |
| `/api/py/provenance` | GET | — | `{source_url, retrieved_at, parser_version}` | — |

## Response JSON Schemas

### PredictionResponse (200)
```json
{
  "prediction": [
    {"numbers": [10, 16, 17, 23, 26, 35], "confidence": [0.33, 0.52, 0.46, 0.43, 0.39, 0.34]}
  ],
  "dream": {"number": 1, "confidence": 0.226},
  "report": {
    "mean_hits": 0.93, "std_hits": 0.87,
    "baseline_mean_hits": 0.95, "improvement": -0.02,
    "mae": 11.12, "dist_distance": 0.500,
    "n_draws": 220
  },
  "provenance": {
    "source_url": "...",
    "retrieved_at": "2026-06-05T15:24:49Z",
    "parser_version": "0.1.0"
  },
  "disclaimer": "Esta herramienta es educativa. La lotería es un juego de azar."
}
```

### TrainingStatus polling
```json
// Durante entrenamiento:
{"status": "training", "progress": 45, "total": 220}

// Al completar:
{"status": "complete", "result": { ... PredictionResponse ... }}

// Error:
{"status": "error", "detail": "mensaje de error"}
```

## Implementation Notes

- **Lazy loading del modelo**: Usar `@property` o función con `functools.lru_cache` en MLService para cargar el modelo una sola vez.
- **Thread safety**: El entrenamiento se ejecuta en un thread separado. Usar `threading.Lock` para proteger el estado de entrenamiento.
- **Singleton MLService**: Instancia única que mantiene el modelo en memoria y el estado de entrenamiento.
- **Reentrenamiento automático**: FR-010 — antes de predecir, comparar count de draws en DB vs `model.n_draws_`. Si hay más, iniciar entrenamiento asíncrono.
