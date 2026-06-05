# Research: Frontend ML Dashboard

**Phase**: 0 — Outline & Research
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Decisions

### Route Path

- **Decision**: `/ml-dashboard`
- **Rationale**: Nombre descriptivo e intuitivo. Coherente con la convención de rutas existente (`/simulation-lab`). La ruta es independiente y no interfiere con las existentes (`/`, `/simulation-lab`).
- **Alternatives considered**: `/dashboard` (demasiado genérico), `/predict` (no refleja stats + provenance), `/ml-forecast` (anglicismo innecesario).

### API Client Architecture

- **Decision**: Fetch wrapper tipado en `lib/api/client.ts`
- **Rationale**: Los endpoints de la API tienen tipos definidos (OpenAPI). Un wrapper centralizado permite tipado fuerte, manejo consistente de errores y facilita el testing. Cada sección del dashboard (prediction, stats, provenance) usa el wrapper, no fetch directo.
- **Alternatives considered**: SWR/React Query (overkill para 4 endpoints sin caché server-side), fetch directo en cada componente (duplicación de lógica de error/polling).

### TypeScript Types

- **Decision**: Definir manualmente en `types/api.ts` usando `openapi-typescript` como referencia inicial
- **Rationale**: La API FastAPI genera OpenAPI automáticamente en `/api/py/openapi.json`. Se ejecutará `npx openapi-typescript` para generar la base, pero se mantendrán manualmente los tipos para garantizar sincronización estable. Los tipos incluyen: `PredictionResponse`, `StatsResponse`, `ProvenanceResponse`, `HealthResponse`, `TrainingStatusResponse`.
- **Alternatives considered**: Solo manual (más mantenimiento), solo generado (fragilidad si la API cambia en desarrollo).

### Concurrently Dev Script

- **Decision**: `npm run dev:all` → `concurrently "next dev" "cd backend && uv run uvicorn api.main:app --port 8000"`
- **Rationale**: Un solo comando arranca ambos servidores. El script se añade a `package.json` scripts. `concurrently` se instala como devDependency.
- **Alternatives considered**: tmux/screen (dependencia externa), dos terminales manuales (fricción), Makefile (portabilidad).

### Polling Strategy

- **Decision**: `setInterval` simple con intervalo de 3 segundos. Máximo 40 intentos (~2 minutos). Si se alcanza el límite sin completarse, mostrar error con opción de reintentar.
- **Rationale**: El entrenamiento lleva ~84s en el peor caso. Polling cada 3s da feedback sin saturar. El límite de 40 intentos cubre 2 minutos (margen sobre el peor caso).
- **Alternatives considered**: WebSocket (overkill), polling exponencial (innecesario para un solo entrenamiento).

### Error Handling Strategy

- **Decision**: Errores aislados por sección con estado local en cada componente.
- **Rationale**: FR-009 requiere granularidad — una sección fallida no bloquea las demás. Cada sección (PredictionCard, StatsSection, ProvenanceBlock) maneja su propio estado de carga/error. El DashboardPage coordina la carga inicial pero no propaga errores entre secciones.
- **Alternatives considered**: Error boundary global (demasiado agresivo), estado centralizado (acoplamiento innecesario).

### Navigation Link

- **Decision**: Añadir un enlace "ML Dashboard" en el header/layout de la aplicación.
- **Rationale**: Q2 del clarify session. El enlace se añade en `app/layout.tsx` como un link adicional junto a la navegación existente. No modifica contenido de las páginas existentes.

## Dependencies

| Dependency | Version | Type | Purpose |
|------------|---------|------|---------|
| `concurrently` | latest | devDependency | Arrancar ambos servidores con un comando |
| `openapi-typescript` | latest | devDependency | Generar tipos TypeScript desde OpenAPI |

No se requieren nuevas dependencias de runtime — chart.js, lucide-react, tailwindcss ya están en el proyecto.

## Constraints

- Sin autenticación — dashboard público
- Sin server-side rendering para datos de API — todo via fetch cliente
- El rewrite de Next.js (`/api/py/*` → `localhost:8000`) ya está configurado
- El layout existente solo recibe un enlace adicional, no se rediseña
