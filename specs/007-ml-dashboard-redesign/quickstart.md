# Quickstart: ML Dashboard Redesign

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Prerequisites

- El ML Dashboard actual (feature 006) debe estar implementado y funcionando
- FastAPI sidecar corriendo en puerto 8000
- Next.js dev server en puerto 3000

## Validation Scenarios

### Scenario 1: Layout de dos columnas

```bash
open http://localhost:3000/ml-dashboard
```

**Esperado**: La página muestra un layout de dos columnas:
- **Izquierda (5/12)**: Boleto blanco con matriz 1-40 y Número Sueño
- **Derecha (7/12)**: Panel oscuro con botón gradiente, métricas, disclaimer

### Scenario 2: Fidelidad visual del boleto

Comparar visualmente con `http://localhost:3000/` (Generador EuroDreams):

**Esperado**: Ambos boletos deben verse indistinguibles en calidad:
- Fondo blanco con bordes `rounded-3xl`
- Barra degradada rosa-púrpura en la parte superior
- Grid 5×8 con números 1-40
- Los predichos resaltados con gradiente y escala
- Número Sueño en fondo ámbar con círculos

### Scenario 3: Botón de acción

**Esperado**: El botón "Obtener nueva predicción" usa el mismo gradiente, hover scale y blur que "Generar Nueva Combinación" en la página principal.

### Scenario 4: Métricas walk-forward

1. Asegurar que el modelo está cacheado (ejecutar curl una vez)
2. Recargar `/ml-dashboard`

**Esperado**: Las métricas (mean_hits, improvement, MAE) se muestran como tarjetas oscuras en el panel derecho, con iconos de color según su valor (verde si positivo, rojo si negativo).

### Scenario 5: Cold start

1. Si el modelo no está cacheado (o reiniciar FastAPI)
2. Navegar a `/ml-dashboard`

**Esperado**: La columna izquierda muestra un overlay de carga con spinner. El panel derecho se muestra con sus secciones (stats, provenance) cargando. Al completarse el entrenamiento, el overlay se reemplaza por el boleto.

### Scenario 6: Responsive

1. Reducir el viewport a <768px de ancho

**Esperado**: Las columnas se apilan verticalmente: boleto arriba, panel debajo. Todo sigue siendo legible y funcional.

### Scenario 7: Estadísticas y procedencia

**Esperado**: En el panel derecho, bajo las métricas y el disclaimer, se ven:
- Números calientes (top 10) en verde
- Números fríos (top 10) en rojo
- Frecuencias del Número Sueño
- Bloque de procedencia con fuente, fecha y versión del parser

### Scenario 8: Estados de error

1. Detener FastAPI
2. Recargar `/ml-dashboard`

**Esperado**: Cada sección con error muestra su propia tarjeta de error (estilo rosa/rojo, icono, mensaje). Las secciones no fallidas siguen funcionando. La navegación y el resto de la app no se ven afectados.

## Design Reference

El diseño de referencia es `app/page.tsx` (Generador EuroDreams en `/`). Todos los estilos, colores, gradientes, sombras y animaciones deben copiarse directamente de ese archivo.
