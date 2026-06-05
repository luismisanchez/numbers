# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] — 2026-06-05

### Added

- **Post-filtro Frankenstein** — El modelo ML genera 10 candidatos, el engine Frankenstein (score_combo) selecciona el mejor en zona ideal [25-35/42]. Mezcla ML + estadística clásica. ([#010](./specs/010-ml-frankenstein-postfilter/spec.md))
- **Explorador de importancia de features** — Nuevo endpoint `GET /api/py/feature-importance` y gráfico de barras en el dashboard. Muestra las top 15 features del modelo coloreadas por categoría. ([#009](./specs/009-feature-importance/spec.md))
- **Features Frankenstein en modelo ML** — El pipeline entrena y compara dos modelos (con/sin 10 puntuaciones Frankenstein). `run_comparison()` despliega automáticamente el ganador. ([#008](./specs/008-frankenstein-ml-features/spec.md))
- **Botón "Reentrenar modelo"** — Fuerza reentrenamiento completo con comparación baseline vs Frankenstein. ([#007](./specs/007-ml-dashboard-redesign/spec.md))
- **Overlay de progreso con timer** — Barra de progreso suave durante entrenamiento mediante hebra temporizadora. ([#006](./specs/006-frontend-dashboard/spec.md))

### Changed

- **Rediseño completo del ML Dashboard** — Nuevo layout de dos columnas: boleto blanco a la izquierda (réplica del Generador EuroDreams) y panel oscuro de métricas a la derecha. Componentes antiguos eliminados (PredictionCard, StatsSection, ProvenanceBlock, TrainingProgress). ([#007](./specs/007-ml-dashboard-redesign/spec.md))
- **ML Dashboard inicial** — Nueva página `/ml-dashboard` con predicción ML, polling automático, estadísticas y procedencia. Sin modificar páginas existentes. ([#006](./specs/006-frontend-dashboard/spec.md))

### Fixed

- **Prevención de doble entrenamiento** — `get_or_train_model()` verifica si ya hay entrenamiento en curso antes de lanzar un nuevo thread. ([#008](./specs/008-frankenstein-ml-features/spec.md))
- **Timeout de polling aumentado** — 40→70 intentos para cubrir la comparación dual (~160s). ([#008](./specs/008-frankenstein-ml-features/spec.md))
- **Progreso real durante walk-forward** — Timer thread estima progreso cuando el entrenamiento se estanca. ([#007](./specs/007-ml-dashboard-redesign/spec.md))

## [0.5.0] — 2026-06-05

### Added

- **API Sidecar FastAPI** — Nuevo backend Python con FastAPI en puerto 8000. Proxy desde Next.js (`/api/py/*`). Endpoints: predict, health, training/status, stats, provenance. ([#005](./specs/005-fastapi-sidecar-api/spec.md))
- **Entrenamiento asíncrono** — El modelo se entrena en background thread con polling de progreso.
- **MLService singleton** — Gestión del ciclo de vida del modelo con thread safety.
- **Documentación de la API** en `/api/py/docs` (OpenAPI/Swagger).

## [0.4.0] — 2026-06-04

### Added

- **Modelo temporal ML** — Random Forest multi-output (40 salidas, una por número). Walk-forward validation con 220 folds. Features: gaps, frecuencias (10/30/total), autocorrelación. Baseline por frecuencia. ([#004](./specs/004-temporal-ml-predict/spec.md))
- **Persistencia del modelo** — Guardado en `.pkl` con detección de versiones (`n_draws_`).
- **Evaluación walk-forward** — Validación temporal con métricas: mean_hits, std_hits, MAE, distribución.

## [0.3.0] — 2026-06-03

### Added

- **Backend Python ML** — Estructura de proyecto Python con uv, scikit-learn, pandas. Módulos: train, evaluate, persistence, engine. ([#003](./specs/003-python-ml-backend/spec.md))
- **Pipeline de entrenamiento** — Random Forest classifier con features de gaps, frecuencias, autocorrelación.
- **Corrección vulnerabilidades npm** — Dependencias actualizadas. ([#002](./specs/002-fix-npm-vulnerabilities/spec.md))

## [0.2.0] — 2026-05-20

### Added

- **Backtesting histórico Monte Carlo** — Simulación de 1000 generaciones contra 254 sorteos reales. Validación de las 9 reglas del engine. ([#001](./specs/001-historical-backtesting-monte/spec.md))

## [0.1.0] — 2026-05-15

### Added

- **Motor Frankenstein v4** — 9 reglas estadísticas ponderadas por frecuencia histórica.
- **Generador de combinaciones** — Búsqueda en espacio de candidatos con puntuación por zona ideal [25-35/42].
- **Interfaz web** — Next.js 16 con React 19, Tailwind CSS, chart.js.
- **Página principal** — Boleto blanco con grid 5×8 + Número Sueño + panel de auditoría.
- **Simulation Lab** — Entorno interactivo de simulación.
- **Análisis histórico** — Script `analyze_history.js` con 254 sorteos.
- **Fuente de datos** — Integración con Google Sheets de Lotoideas.
- **Disclaimer de juego responsable** y Principio IV de la Constitución del proyecto.
