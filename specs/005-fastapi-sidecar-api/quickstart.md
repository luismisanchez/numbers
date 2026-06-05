# Quickstart: FastAPI Sidecar API

## Prerequisites

- Python 3.14 + uv (already available)
- FastAPI + uvicorn installed:
  ```bash
  cd backend/
  uv add fastapi uvicorn
  ```
- Historical data loaded:
  ```bash
  uv run eurodreams load
  ```
- Model trained (optional — FastAPI lo entrena automáticamente):
  ```bash
  uv run eurodreams predict --method temporal
  ```

## Start the API Server

```bash
# Terminal 1: FastAPI sidecar
cd backend/
uv run uvicorn api.main:app --reload --port 8000

# Terminal 2: Next.js frontend (con rewrite)
npm run dev
```

## Validate Endpoints

### 1. Health Check

```bash
curl http://localhost:8000/api/py/health
```

**Expected**: `{"status": "healthy", "model_cached": false, "training_status": "idle"}`

### 2. Predict (first time — triggers async training)

```bash
curl -v http://localhost:8000/api/py/predict?method=temporal
```

**Expected**: HTTP 202 con `Location: /api/py/training/status`

### 3. Poll training progress

```bash
curl http://localhost:8000/api/py/training/status
```

**Expected**: `{"status": "training", "progress": 45, "total": 220}` (durante) o `{"status": "complete", "result": {...}}` (al finalizar)

### 4. Predict with cached model

```bash
curl http://localhost:8000/api/py/predict?method=temporal
```

**Expected**: HTTP 200 con PredictionResponse en < 1s

### 5. Predict engine

```bash
curl "http://localhost:8000/api/py/predict?method=engine&top=3"
```

### 6. Stats

```bash
curl http://localhost:8000/api/py/stats
```

### 7. Provenance

```bash
curl http://localhost:8000/api/py/provenance
```

## Verify Next.js Integration

Con ambos servidores corriendo:

```bash
curl http://localhost:3000/api/py/health
```

**Expected**: Misma respuesta que localhost:8000 (Next.js proxy funciona)

Para detalles, ver:
- [Contracts](contracts/) — especificación completa de endpoints
- [Plan](plan.md) — estructura de archivos
- [Research](research.md) — decisiones técnicas
