# Research: ML Dashboard Redesign

**Phase**: 0 — Outline & Research
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Decisions

Todas las decisiones visuales se derivan directamente del diseño de referencia existente en `app/page.tsx` (Generador EuroDreams). No se requiere investigación externa.

### Layout

- **Decision**: Layout de dos columnas con `md:grid-cols-12`
- **Rationale**: Copia exacta del layout del Generador. Columna izquierda (5/12) para el boleto blanco, columna derecha (7/12) para el panel de métricas.
- **Reference**: `app/page.tsx` línea 165: `<div className="grid md:grid-cols-12 gap-8 items-start">`

### Boleto Blanco (MLTicket)

- **Decision**: Réplica exacta del boleto del Generador
- **Rationale**: El usuario pide explícitamente que se vea igual. El diseño incluye: fondo blanco (`bg-white rounded-3xl`), barra degradada superior rosa-púrpura, sombra pronunciada (`shadow-2xl shadow-indigo-500/10`), título "EuroDreams", grid de números 5×8.
- **Reference**: `app/page.tsx` líneas 168-240

### Matriz de Números

- **Decision**: Grid de 5 columnas para números 1-40
- **Rationale**: Misma disposición que el Generador. Los 6 números predichos se resaltan con gradiente rosa-púrpura, escala 110%, ring blanco. Los no seleccionados se muestran en gris claro sobre fondo blanco con borde sutil.
- **Reference**: `app/page.tsx` líneas 179-198

### Número Sueño

- **Decision**: Sección ámbar con 5 círculos, el predicho resaltado
- **Rationale**: Mismo diseño que el Generador: fondo ámbar claro (`bg-amber-50/50`), círculos con borde, el sueño predicho con fondo ámbar sólido y sombra.
- **Reference**: `app/page.tsx` líneas 201-240

### Panel Derecho (MLMetricsPanel)

- **Decision**: Panel oscuro unificado con botón, métricas, disclaimer, stats y provenance
- **Rationale**: En el Generador, el panel derecho contiene el botón "Generar Nueva Combinación" y la Auditoría Matemática. En el ML Dashboard, el panel derecho contendrá: botón "Obtener nueva predicción" (mismo estilo), métricas walk-forward en tarjetas oscuras, disclaimer, y luego las secciones de hot/cold numbers y procedencia.
- **Reference**: `app/page.tsx` líneas 243-361

### Botón de Acción

- **Decision**: Réplica del botón del Generador
- **Rationale**: Gradiente rosa-púrpura-índigo, texto blanco, efecto hover scale, blur en hover, fondo oscuro interior. Incluye icono Sparkles y texto "Obtener nueva predicción".
- **Reference**: `app/page.tsx` líneas 246-265

### Cold Start (MLTrainingOverlay)

- **Decision**: Ocupa la posición del boleto (columna izquierda) con spinner y texto
- **Rationale**: Mientras el modelo se entrena, la columna izquierda muestra el overlay de carga. Al completarse, se reemplaza suavemente por el boleto. El panel derecho se muestra igual (sin datos de predicción aún).

### Colores y Tokens

| Elemento | Color/Clase | Referencia |
|----------|-------------|------------|
| Fondo página | `bg-slate-900` con gradiente radial | page.tsx L125 |
| Boleto | `bg-white` | page.tsx L168 |
| Nº seleccionado | `bg-gradient-to-br from-pink-500 to-purple-600` | page.tsx L188 |
| Nº no seleccionado | `bg-white text-slate-400 border border-slate-200` | page.tsx L190 |
| Sueño activo | `bg-amber-400 border-amber-400` | page.tsx L214 |
| Botón gradiente | `from-pink-500 via-purple-500 to-indigo-500` | page.tsx L249 |
| Panel derecho | `bg-slate-800/50 border-slate-700` | page.tsx L268 |
| Verde métrica | `text-emerald-400` / `bg-emerald-500/20` | page.tsx L19-20 |
| Ámbar métrica | `text-amber-400` / `bg-amber-500/20` | page.tsx L21-22 |
| Rojo métrica | `text-rose-400` / `bg-rose-500/20` | page.tsx L23-24 |

## Dependencies

No se requieren nuevas dependencias. Todo el diseño se implementa con Tailwind CSS (ya existente).

## Constraints

- El diseño de referencia (`app/page.tsx`) es la única fuente de verdad para estilos
- No se pueden introducir nuevos tokens de color, gradientes, sombras o animaciones que no existan en el diseño de referencia
- La funcionalidad existente no puede degradarse — las llamadas API, el polling, el manejo de errores deben seguir funcionando idéntico
- Los componentes antiguos deben eliminarse o renombrarse para evitar duplicación
