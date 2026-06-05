# Feature Specification: ML Dashboard Redesign

**Feature Branch**: `007-ml-dashboard-redesign`  
**Created**: 2026-06-05  
**Status**: Draft  
**Input**: User description: "Rediseñar el ML Dashboard para que use el mismo layout visual que la página principal del Generador EuroDreams: boleto blanco a la izquierda con matriz de números y Número Sueño, panel de estadísticas/métricas a la derecha"

## Clarifications

No [NEEDS CLARIFICATION] markers — todas las decisiones se derivan directamente del diseño ya existente en la página principal (`app/page.tsx`).

## User Scenarios & Testing

### User Story 1 - Ver predicción ML con diseño de boleto (Priority: P1)

Un usuario visita el ML Dashboard y ve la predicción temporal presentada exactamente como el boleto de lotería del Generador EuroDreams: una matriz blanca de 40 números a la izquierda con los predichos resaltados en rosa/púrpura, un Número Sueño en ámbar, y a la derecha un panel oscuro con las métricas walk-forward, el disclaimer y un botón "Obtener nueva predicción" con gradiente.

**Why this priority**: Es el cambio visual principal — el diseño de boleto es más atractivo, reconocible y consistente con el resto de la aplicación.

**Independent Test**: La página del ML Dashboard muestra un boleto blanco a la izquierda con los números ML resaltados, y un panel oscuro de métricas a la derecha, visualmente indistinguible en calidad del diseño del Generador EuroDreams.

**Acceptance Scenarios**:

1. **Given** el modelo está cacheado, **When** el usuario navega a `/ml-dashboard`, **Then** ve en la izquierda un boleto blanco con fondo degradado superior rosa-púrpura, título "EuroDreams" (como el original), matriz 5×8 de números 1-40 con los 6 predichos resaltados en gradiente rosa-púrpura con escala aumentada, y debajo la sección del Número Sueño en fondo ámbar.

2. **Given** el modelo está cacheado, **When** se muestra el boleto, **Then** en el panel derecho ve las métricas walk-forward (mean_hits, improvement, MAE, std_hits), el disclaimer de juego responsable, y un botón gradiente "Obtener nueva predicción" idéntico en estilo al botón "Generar Nueva Combinación" de la página principal.

3. **Given** el modelo está en entrenamiento (cold start), **When** el usuario navega a la página, **Then** ve un estado de carga con el mismo estilo visual (spinner, texto "Entrenando modelo...") que se reemplaza por el boleto al completarse.

---

### User Story 2 - Ver estadísticas y procedencia integradas (Priority: P2)

El usuario ve las estadísticas históricas y la procedencia de datos en un panel derecho unificado, al estilo de la Auditoría Matemática del Generador EuroDreams (tarjetas oscuras con iconos, métricas formateadas).

**Why this priority**: Consolida la información secundaria en el mismo layout que los usuarios ya conocen.

**Independent Test**: El panel derecho incluye tarjetas para métricas walk-forward, disclaimer, estadísticas (hot/cold numbers) y procedencia, todo en el mismo estilo visual oscuro con bordes, iconos y etiquetas.

**Acceptance Scenarios**:

1. **Given** los datos de stats están disponibles, **When** el usuario ve el panel derecho, **Then** las estadísticas se muestran como tarjetas oscuras con iconos y formato coherente con el panel de Auditoría Matemática.

2. **Given** los datos de procedencia están disponibles, **When** el usuario ve el panel derecho, **Then** la procedencia se muestra como una tarjeta más abajo, con iconos para fuente, fecha y versión.

---

### Edge Cases

- **Cold start**: Mientras el modelo se entrena, se muestra un overlay/spinner en la posición del boleto. Al completarse, el boleto aparece con animación.
- **API caída**: El panel derecho muestra error con estilo consistente (tarjeta rosa/roja como en la página principal).
- **Sin datos de stats**: La sección de estadísticas en el panel derecho muestra "No disponible" sin romper el layout.
- **Responsive**: En móvil, el layout de dos columnas se apila verticalmente (boleto arriba, panel debajo), igual que en la página principal.

## Requirements

### Functional Requirements

- **FR-001**: El ML Dashboard DEBE usar el mismo layout de dos columnas que la página principal: columna izquierda (5/12) para el boleto blanco, columna derecha (7/12) para el panel de métricas/información.
- **FR-002**: El boleto blanco DEBE tener el mismo estilo visual que el del Generador EuroDreams: fondo blanco, bordes redondeados (`rounded-3xl`), sombra pronunciada (`shadow-2xl`), barra degradada superior rosa-púrpura, título "EuroDreams" en texto oscuro.
- **FR-003**: La matriz de números (1-40) DEBE usar grid de 5 columnas. Los números predichos por el ML DEben resaltarse con el mismo estilo que los números seleccionados en el Generador (gradiente rosa-púrpura, escala 110%, ring blanco).
- **FR-004**: El Número Sueño DEBE mostrarse en el mismo estilo que el original: fondo ámbar claro, círculos con borde, el predicho resaltado con fondo ámbar sólido y sombra.
- **FR-005**: El panel derecho DEBE incluir: botón gradiente "Obtener nueva predicción", métricas walk-forward (mean_hits, improvement, MAE, std_hits) en tarjetas oscuras, disclaimer de juego responsable, y secciones de estadísticas (hot/cold numbers, dream frequencies) y procedencia.
- **FR-006**: El botón "Obtener nueva predicción" DEBE tener el mismo estilo que "Generar Nueva Combinación": gradiente rosa-púrpura-índigo, texto blanco, efecto hover scale, efecto blur en hover.
- **FR-007**: El disclaimer DEBE mostrarse en el mismo formato que en la página principal (texto informativo dentro del panel, no como bloque separado).
- **FR-008**: El estado de cold start DEBE mostrar un indicador de carga con el estilo visual de la app (spinner, animación pulse) en lugar del boleto, reemplazándose suavemente cuando el modelo esté listo.
- **FR-009**: El layout DEBE ser responsive — en viewports móviles las columnas se apilan (boleto arriba, panel debajo).

### Key Entities

- **MLTicket**: Componente que reemplaza a PredictionCard. Renderiza el boleto blanco con matriz numérica y Número Sueño, siguiendo el diseño del Generador EuroDreams.
- **MLMetricsPanel**: Componente que reemplaza la sección de métricas + stats + provenance. Panel derecho unificado con tarjetas oscuras, botón de acción, disclaimer, estadísticas y procedencia.
- **MLTrainingOverlay**: Componente que reemplaza a TrainingProgress. Muestra el estado de cold start con estilo coherente, posicionado donde iría el boleto.

## Success Criteria

### Measurable Outcomes

- **SC-001**: El ML Dashboard es visualmente indistinguible en calidad del Generador EuroDreams — un usuario no puede decir qué página tiene "mejor" diseño sin leer el contenido.
- **SC-002**: La matriz de números (1-40) usa el mismo grid de 5 columnas y el mismo sistema de resaltado que el Generador.
- **SC-003**: El botón de acción principal usa el mismo gradiente, animación hover y estilo que el botón del Generador.
- **SC-004**: En viewport móvil (<768px), las columnas se apilan verticalmente sin pérdida de funcionalidad.
- **SC-005**: El disclaimer de juego responsable es visible sin necesidad de scroll, siguiendo el Principio IV de la constitución.
- **SC-006**: La funcionalidad existente (predicción vía API, polling, stats, provenance) no se degrada — solo cambia la presentación visual.

## Assumptions

- **Reutilización de estilos**: Todos los estilos (colores, gradientes, sombras, bordes, animaciones) se copian directamente del Generador EuroDreams (`app/page.tsx`). No se introducen nuevos tokens de diseño.
- **Misma paleta de colores**: Rosa/púrpura para números seleccionados, ámbar para Número Sueño, slate/gris para panel derecho, verde/ámbar/rojo para métricas según su valor.
- **Layout de dos columnas**: Se usa `md:grid-cols-12` con `md:col-span-5` para el boleto y `md:col-span-7` para el panel, como en el original.
- **Sin cambios en la lógica de negocio**: Solo cambia la presentación visual. Los datos, las llamadas API, el polling y el manejo de errores se mantienen.
- **Componentes existentes**: Los componentes actuales (PredictionCard, StatsSection, ProvenanceBlock, TrainingProgress) se pueden reemplazar o refactorizar — no es necesario mantenerlos si el nuevo diseño los sustituye.
- **Background consistente**: El fondo oscuro con gradiente radial (`bg-slate-950 bg-[radial-gradient(ellipse_at_top,_...)]`) se mantiene igual que el del ML Dashboard actual.
