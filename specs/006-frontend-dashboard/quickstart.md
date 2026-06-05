# Quickstart: Frontend ML Dashboard

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Prerequisites

- Node.js + npm (para Next.js)
- Python 3.14 + uv (para FastAPI sidecar)
- FastAPI corriendo en puerto 8000 (ver [backend/README.md](../../backend/README.md))

## Setup

```bash
# 1. Instalar dependencias del frontend (desde raíz del proyecto)
npm install
npm install -D concurrently openapi-typescript

# 2. Verificar que el rewrite de Next.js está configurado
#    next.config.ts debe tener:
#    async rewrites() {
#      return [{ source: "/api/py/:path*", destination: "http://127.0.0.1:8000/api/py/:path*" }]
#    }

# 3. Generar tipos TypeScript desde OpenAPI (opcional, documentación)
npx openapi-typescript http://localhost:8000/openapi.json -o types/api.gen.ts

# 4. Arrancar ambos servidores con un solo comando
npm run dev:all
```

## Validation Scenarios

### Scenario 1: Verificar que la página carga

```bash
# Abrir navegador en:
open http://localhost:3000/ml-dashboard
```

**Esperado**: La página carga sin errores. Se ve el título del dashboard y un indicador de carga.

### Scenario 2: Predicción con modelo cacheado

1. Asegurar que el modelo ya ha sido entrenado (ejecutar `curl http://localhost:8000/api/py/predict?method=temporal` una vez)
2. Navegar a `http://localhost:3000/ml-dashboard`

**Esperado**: En menos de 3 segundos se muestran:
- 6 números predichos con sus confianzas
- Número Sueño
- Métricas walk-forward (mean_hits, improvement)
- Disclaimer de juego responsable

### Scenario 3: Cold start (modelo no cacheado)

1. Si el modelo nunca se ha entrenado o se ha reiniciado el servidor:
2. Navegar a `http://localhost:3000/ml-dashboard`

**Esperado**: Se muestra una barra de progreso "Entrenando modelo..." que hace polling automático. Al completarse (~84s), se muestra la predicción completa.

### Scenario 4: Ver estadísticas y procedencia

**Esperado**: Haciendo scroll hacia abajo se ven:
- Tabla de números calientes (más frecuentes)
- Tabla de números fríos (menos frecuentes)
- Frecuencias del Número Sueño
- Bloque de procedencia: URL de origen, fecha de descarga, versión del parser

### Scenario 5: API no disponible

1. Detener FastAPI (`Ctrl+C` en el terminal de FastAPI)
2. Recargar `http://localhost:3000/ml-dashboard`

**Esperado**: La sección de predicción muestra "El servidor de análisis no está disponible" con instrucciones. Las demás secciones (stats, provenance) también muestran error. La navegación y el resto de la app siguen funcionando.

### Scenario 6: Servidor único (dev:all)

```bash
npm run dev:all
```

**Esperado**: Un solo comando arranca Next.js (puerto 3000) y FastAPI (puerto 8000). La app es accesible en `http://localhost:3000`.

## Contracts

Ver [contracts/api.md](contracts/api.md) para detalles de los endpoints consumidos.

## Data Model

Ver [data-model.md](data-model.md) para componentes, tipos y estados.
