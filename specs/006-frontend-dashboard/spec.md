# Feature Specification: Frontend ML Dashboard

**Feature Branch**: `006-frontend-dashboard`  
**Created**: 2026-06-05  
**Status**: Draft  
**Input**: User description: "Dashboard frontend que consuma la API FastAPI sidecar para predicciones ML, estadísticas y procedencia de datos. Incluye script concurrently para desarrollo y typescript types generados desde OpenAPI. La interfaz actual debe permanecer intacta."

## Clarifications

### Session 2026-06-05

- Q: ¿Cómo se organizan las secciones en la página? → A: Una sola página scrollable. Predicción arriba (siempre visible al cargar), luego estadísticas, luego procedencia. Carga progresiva por sección.
- Q: ¿Cómo accede el usuario al dashboard? → A: Añadir un enlace en la navegación existente (layout) para acceder al dashboard sin modificar contenido de páginas existentes.
- Q: ¿La predicción se auto-refresca o es estática? → A: Estática al cargar. Botón "Obtener nueva predicción" para refrescar manualmente.

## User Scenarios & Testing

### User Story 1 - Ver predicción ML en el navegador (Priority: P1)

Un usuario llega a la aplicación y quiere ver la próxima combinación predicha por el modelo temporal, sin necesidad de abrir el terminal. La página muestra el resultado de la predicción con indicación del estado de carga y polling automático si el modelo se está entrenando.

**Why this priority**: Es la funcionalidad core del dashboard — el valor principal de la API ahora es visible para cualquier visitante sin conocimientos técnicos.

**Independent Test**: Navegar a la vista de predicción muestra una predicción temporal (6 números + Número Sueño + métricas walk-forward) obtenida de la API. Si es la primera carga (modelo frío), muestra indicador de progreso y polling hasta que la predicción esté lista.

**Acceptance Scenarios**:

1. **Given** el servidor FastAPI está corriendo y el modelo ya está cacheado, **When** el usuario navega a la vista de dashboard, **Then** ve los 6 números predichos, el Número Sueño, las métricas walk-forward (mean_hits, improvement), y el disclaimer de juego responsable — todo sin esperar más de 3 segundos.

2. **Given** el servidor FastAPI está corriendo por primera vez (sin modelo cacheado), **When** el usuario navega a la vista de dashboard, **Then** ve un indicador "Entrenando modelo..." con una barra de progreso que hace polling automático, y al completarse muestra la predicción completa.

3. **Given** el entrenamiento del modelo falla, **When** el usuario está en la vista de dashboard, **Then** ve un mensaje de error claro con opciones para reintentar.

---

### User Story 2 - Ver estadísticas históricas y procedencia de datos (Priority: P2)

El usuario puede explorar las estadísticas históricas de los sorteos (números calientes/fríos, frecuencias del Número Sueño) y la procedencia de los datos desde una vista integrada en el dashboard.

**Why this priority**: Proporciona contexto de datos que complementa la predicción y demuestra la transparencia de la herramienta (Principio VI de la constitución).

**Independent Test**: La vista incluye una tabla de números calientes y fríos, frecuencias de sueño, y bloque de procedencia — todo cargado de `/api/py/stats` y `/api/py/provenance`.

**Acceptance Scenarios**:

1. **Given** la API está disponible, **When** el usuario ve la sección de estadísticas, **Then** ve los 10 números más calientes y más fríos con su frecuencia y porcentaje.

2. **Given** la API está disponible, **When** el usuario ve la sección de procedencia, **Then** ve la URL de origen, la fecha de descarga y la versión del parser utilizada.

3. **Given** la API de estadísticas falla, **When** el usuario está en la vista, **Then** ve un estado de error para esa sección mientras el resto del dashboard sigue funcionando.

---

### User Story 3 - Desarrollar con ambos servidores simultáneamente (Priority: P3)

Un desarrollador quiere arrancar FastAPI y Next.js juntos con un solo comando, sin tener que abrir dos terminales.

**Why this priority**: Mejora la experiencia de desarrollo diaria y reduce fricción al trabajar en el frontend.

**Independent Test**: Ejecutar un solo comando arranca ambos servidores y la aplicación es accesible desde el navegador.

**Acceptance Scenarios**:

1. **Given** las dependencias están instaladas, **When** el desarrollador ejecuta `npm run dev:all` (o comando equivalente), **Then** ambos servidores (Next.js y FastAPI) arrancan y la aplicación es accesible en `http://localhost:3000`.

---

### Edge Cases

- **Modelo en entrenamiento (cold start)**: La vista muestra polling automático con barra de progreso. El usuario no necesita hacer clic para refrescar.
- **API no disponible (FastAPI caído)**: La vista muestra un mensaje claro "El servidor de análisis no está disponible" con instrucciones para arrancarlo, sin romper el resto de la app base.
- **Error parcial en datos**: Si `/api/py/stats` falla pero `/api/py/predict` funciona, la predicción se muestra igual y la sección de stats muestra el error localmente.
- **Disclaimer no visible**: El disclaimer de juego responsable es siempre visible en el área de predicción, nunca oculto por scroll o interacción.
- **Navegación**: La interfaz existente (Generador EuroDreams en `/` y Simulation Lab en `/simulation-lab`) permanece inalterada. La nueva vista es una página independiente accesible mediante un enlace en la navegación del layout.

## Requirements

### Functional Requirements

- **FR-001**: System MUST proporcionar una nueva página web en una ruta independiente (e.g., `/ml-dashboard`) que muestre el dashboard de predicción ML sin modificar las páginas existentes. La página será scrollable con carga progresiva por sección: predicción (arriba), luego estadísticas, luego procedencia.
- **FR-002**: System MUST consumir `GET /api/py/predict?method=temporal` para obtener y mostrar los números predichos, confianzas, Número Sueño, y métricas walk-forward. La predicción se carga al entrar a la página y permanece estática. Un botón "Obtener nueva predicción" permite refrescarla manualmente.
- **FR-003**: System MUST implementar polling automático a `/api/py/training/status` cuando el modelo esté en entrenamiento (respuesta 202), mostrando una barra de progreso al usuario.
- **FR-004 (Constitution)**: System MUST mostrar el disclaimer de juego responsable (Principio IV) de forma prominente junto a los resultados de predicción, cumpliendo FR-008 de la especificación de la API.
- **FR-005**: System MUST consumir `GET /api/py/stats` para mostrar números calientes, números fríos y frecuencias del Número Sueño.
- **FR-006 (Constitution)**: System MUST consumir `GET /api/py/provenance` para mostrar la procedencia de los datos (URL de origen, fecha de descarga, versión del parser), cumpliendo el Principio VI.
- **FR-007**: System MUST definir tipos TypeScript tipados para todas las respuestas de la API (PredictionResponse, StatsResponse, ProvenanceResponse, HealthResponse, TrainingStatusResponse), ya sea mediante generación OpenAPI o definición manual.
- **FR-008**: System MUST añadir un script de desarrollo que arranque simultáneamente Next.js (puerto 3000) y FastAPI (puerto 8000) mediante `concurrently` (o herramienta equivalente) con un solo comando.
- **FR-009**: System MUST manejar estados de carga, error y vacío de forma granular por sección (una sección fallida no bloquea las demás).
- **FR-010**: El dashboard MUST ser responsive, funcionando correctamente en móvil y escritorio.

### Key Entities

- **DashboardPage**: Página independiente que contiene las secciones de predicción, estadísticas y procedencia.
- **PredictionCard**: Componente que muestra la predicción temporal con números, confianzas, Número Sueño, métricas walk-forward y disclaimer.
- **StatsSection**: Componente que muestra números calientes/fríos y frecuencias del Número Sueño.
- **ProvenanceBlock**: Componente que muestra información de procedencia de datos.
- **TrainingProgress**: Componente que muestra barra de progreso con polling automático durante cold start.
- **ApiTypes**: Definiciones TypeScript de los tipos de respuesta de la API FastAPI.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Un usuario puede ver la predicción temporal completa (6 números + Número Sueño + métricas) en menos de 3 segundos desde que navega a la página, cuando el modelo ya está cacheado.
- **SC-002**: La nueva página es accesible en su propia ruta sin modificar ni romper las rutas existentes (`/` y `/simulation-lab`).
- **SC-003**: Un desarrollador puede arrancar ambos servidores con un solo comando y acceder a la aplicación completa desde `http://localhost:3000`.
- **SC-004**: Cada sección del dashboard gestiona su propio estado de carga/error de forma independiente — una sección fallida no impide que las demás se muestren.
- **SC-005**: El disclaimer de juego responsable es visible sin necesidad de scroll en la vista de predicción, tanto en móvil como en escritorio.
- **SC-006**: Las respuestas de la API están tipadas en TypeScript, permitiendo autocompletado y verificación de tipos en tiempo de compilación.

## Assumptions

- **Nueva ruta**: La vista de predicción se alojará en una ruta como `/ml-dashboard`. El nombre exacto se decidirá durante la planificación.
- **Desarrollo con dos servidores**: El script `concurrently` arrancará Next.js en puerto 3000 y FastAPI en puerto 8000. Cada servidor mantiene su propia configuración.
- **UI existente intacta**: Las páginas actuales (`/` Generador EuroDreams, `/simulation-lab`) y sus rutas no se modifican. La nueva página se añade como una ruta adicional en la estructura de App Router.
- **Tipos TypeScript**: Se generarán los tipos a partir del esquema OpenAPI de FastAPI (`/api/py/openapi.json`) o, si la generación automática no es viable, se mantendrán manualmente en `types/api.ts` sincronizados con la API.
- **Sin autenticación**: El dashboard es público como el resto de la aplicación — no se requiere login.
- **Sin caché server-side**: Las llamadas a la API se hacen desde el cliente (fetch en el navegador a través del rewrite de Next.js) para simplificar el modelo de datos.
- **chart.js disponible**: Se reutilizarán las librerías de gráficos existentes (chart.js + react-chartjs-2) para cualquier visualización de estadísticas.
- **Estilo visual**: El dashboard seguirá la misma línea de diseño que la app existente (tailwind, fondo oscuro/gradiente, esquema de colores púrpura/índigo/rosa).
