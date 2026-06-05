# 🎯 Generador Estadístico EuroDreams

![EuroDreams](public/image.png)

## Motivación

Este proyecto nace de la curiosidad de un aficionado a los números y la estadística, **no al juego en sí**. La pregunta de partida es sencilla: si analizamos los resultados históricos de un sorteo como EuroDreams, ¿podemos identificar patrones de dispersión y equilibrio que se repiten con más frecuencia? Este generador es un ejercicio de análisis numérico y programación, no una herramienta de predicción.

No tengo estudios en matemáticas ni estadística, solo curiosidad por los números, por lo que este proyecto nace como divertimiento de un sábado por la mañana de incertidumbre y aburrimiento. Así que si ves algo que no tiene sentido, cosa más que probable según los [estudios de los galardonados premios Ig Nobel de Psicología Kruger, J. y Dunning, D. sobre la audacia de la incompetencia](https://psycnet.apa.org/doiLanding?doi=10.1037%2F0022-3514.77.6.1121), no dudes en no exasperarte y seguir con tu vida 😊

También puedes colaborar en el proyecto si lo deseas. No dudes en abrir un issue o enviar un pull request para convertir este proyecto en un monstruo completamente sin sentido. Cualquier propuesta será validada por algún modelo de IA ocioso.

---

## 📋 Tabla de contenidos

- [El Algoritmo Frankenstein: 9 Reglas Ponderadas](#el-algoritmo-9-reglas-ponderadas-por-frecuencia-histórica)
- [Modelo ML Temporal (Random Forest)](#modelo-ml-temporal-random-forest)
- [ML Dashboard](#ml-dashboard)
- [API Sidecar (FastAPI)](#api-sidecar-fastapi)
- [Features implementadas](#features-implementadas)
- [Roadmap](#roadmap)
- [Fuente de datos](#fuente-de-datos)
- [Juego Responsable](#juego-responsable)
- [Disclaimer](#disclaimer)
- [Créditos](#créditos)

---

## El Algoritmo: 9 Reglas Ponderadas por Frecuencia Histórica

El motor estadístico ("Frankenstein v4") evalúa cada combinación según **9 reglas calibradas empíricamente**. Cada regla otorga 0, 1 o 2 puntos base, multiplicados por un **peso** según la frecuencia de cumplimiento histórico.

### 🟢 Esenciales (×3) — se cumplen en >90% de sorteos reales

| # | Regla | Ideal (2 pts) | Aceptable (1 pt) | Cumplimiento histórico |
|---|---|---|---|---|
| 1 | **Terminaciones** | 5 dígitos finales únicos | 4 ó 6 | **97.2%** |
| 2 | **Filas** | Exactamente 5 | 4 ó 6 | **93.7%** |
| 3 | **Décadas** | Patrón [2-2-1-1] | [3-2-1-0], [3-1-1-1], [2-2-2-0] | **90.5%** |
| 4 | **Gaps** | μ 5–10, max ≤ 15 | μ 4–12, max ≤ 20 | **~90%** |

### 🟡 Frecuentes (×2) — se cumplen en 75-90% de sorteos

| # | Regla | Ideal (2 pts) | Aceptable (1 pt) | Cumplimiento histórico |
|---|---|---|---|---|
| 5 | **Consecutividad** | 0 parejas consecutivas | 1 pareja | **87.4%** |
| 6 | **Paridad** | 3 pares / 3 impares | 2/4 ó 4/2 | **79.9%** |
| 7 | **Columnas** | Patrón [1-1-2-2] | [1-2-3], [1-1-1-1-2] | **75.6%** |
| 8 | **Vecinos grid** | ≤ 2 parejas adyacentes | 3 parejas | **79.9%** |

### ⚪ Variables (×1) — se cumplen en <75% de sorteos

| # | Regla | Ideal (2 pts) | Aceptable (1 pt) | Cumplimiento histórico |
|---|---|---|---|---|
| 9 | **Suma** | 110–136 | 100–145 | **~65%** |

**Puntuación máxima ponderada: 42** (4 reglas ×3 ×2pts + 4 reglas ×2 ×2pts + 1 regla ×1 ×2pts).

### Filosofía: zona realista, no sobreajuste

El análisis histórico revela que los sorteos reales puntúan en una campana centrada en **28-30/42**. Solo el ~1% de sorteos reales alcanza la puntuación máxima. 

En vez de maximizar el score (sobreajuste), el generador **busca combinaciones en la zona central [25-35]** — el rango donde cae el ~60% de sorteos reales. Esto produce combinaciones estadísticamente coherentes sin reducir artificialmente el espacio de candidatos.

Además, el motor usa **generación ponderada**: los números infrarrepresentados en el histórico reciben una probabilidad ligeramente mayor (regresión suave a la media).

---

## Modelo ML Temporal (Random Forest)

Paralelamente al engine Frankenstein, el proyecto incluye un **modelo de Machine Learning** que predice combinaciones usando un **Random Forest** con 40 salidas binarias (una por número).

### Arquitectura

```
MultiOutputClassifier
  └── 40 × RandomForestClassifier (100 trees, max_depth=10)
        └── Features: gaps, frecuencias, autocorrelación
```

### Features (162-172)

| Categoría | Features | Descripción |
|-----------|----------|-------------|
| 🟦 gaps | 40 | Sorteos desde la última aparición de cada número |
| 🟩 frecuencias | 120 | Frecuencia en últimas 10, 30, y total de cada número |
| 🟨 meta | 2 | Autocorrelación entre sorteos consecutivos, índice temporal |
| 🩷 Frankenstein | 10 (opt) | Puntuaciones de las 9 reglas + total (si aplica) |

### Pipeline

1. **Entrenamiento**: Walk-forward validation (~220 folds) con misma semilla (random_state=42)
2. **Comparación**: `run_comparison()` entrena dos modelos (con/sin features Frankenstein) y despliega el ganador
3. **Predicción**: Genera 10 candidatos mediante muestreo ponderado, filtra por puntuación Frankenstein (zona ideal 25-35/42)
4. **Post-filtro Frankenstein**: Elige la mejor combinación entre las top 10 según las reglas estructurales

### Resultados

- **Mean hits**: ~0.93/6 (vs ~0.90 baseline por frecuencia)
- **Modelo baseline**: Las features Frankenstein no mejoraron la precisión (empate técnico)
- **Importancia dominante**: `freq_all_NN` (frecuencia histórica) — las 15 features más importantes son frecuencias
- **Autocorrelación real**: Media observada 0.94/6 vs 0.90 esperado — prácticamente aleatoria

---

## ML Dashboard

El **ML Dashboard** (`/ml-dashboard`) es una interfaz independiente que muestra:

- **Boleto blanco** con la predicción ML (mismo estilo visual que el Generador EuroDreams)
- **Métricas walk-forward**: mean hits, mejora, error, desviación
- **Estadísticas**: números calientes/fríos, frecuencias del Número Sueño
- **Procedencia de datos**: fuente, fecha, versión del parser
- **Importancia de features**: top 15 features del modelo, coloreadas por categoría
- **Reentrenar modelo**: fuerza un nuevo entrenamiento con comparación completa

---

## API Sidecar (FastAPI)

La API ML corre como un **sidecar** en el puerto 8000, con proxying desde Next.js (`/api/py/*` → `localhost:8000`).

| Endpoint | Descripción |
|----------|-------------|
| `GET /api/py/predict` | Predicción temporal (ML) o engine |
| `GET /api/py/health` | Estado del servidor y modelo |
| `GET /api/py/training/status` | Progreso del entrenamiento asíncrono |
| `POST /api/py/retrain` | Forzar reentrenamiento |
| `GET /api/py/stats` | Estadísticas históricas |
| `GET /api/py/provenance` | Procedencia de los datos |
| `GET /api/py/feature-importance` | Importancia de features del modelo |

---

## Features implementadas

| # | Feature | Estado |
|---|---------|--------|
| 001 | Backtesting histórico Monte Carlo | ✅ |
| 002 | Corrección vulnerabilidades npm | ✅ |
| 003 | Backend Python ML | ✅ |
| 004 | Modelo temporal ML (Random Forest) | ✅ |
| 005 | API Sidecar FastAPI | ✅ |
| 006 | Frontend ML Dashboard | ✅ |
| 007 | Rediseño visual ML Dashboard | ✅ |
| 008 | Features Frankenstein en modelo ML | ✅ |
| 009 | Explorador de importancia de features | ✅ |
| 010 | Post-filtro Frankenstein (ML + engine) | ✅ |

---

## Roadmap

- [ ] Engine vs ML: comparativa visual en el dashboard
- [ ] Refresco de datos desde el frontend
- [ ] Navegación entre semanas históricas

---

## Validación del algoritmo

El script `analyze_history.js` valida las 9 reglas contra los sorteos históricos reales. Requiere el servidor en ejecución (`npm run dev`):

```bash
$ node analyze_history.js
```

<details>
<summary>📊 Distribución de puntuación Frankenstein (270 sorteos)</summary>

| Puntuación | Frecuencia |
|------------|------------|
| 25-27/42 | **15.9%** |
| 28-30/42 | **17.8%** (moda) |
| 31-35/42 | **17.5%** |
| Zona ideal [25-35] | **~51%** |

</details>

---

## Fundamentos Estadísticos

| Principio | Aplicación en el algoritmo |
|---|---|
| [**Ley de los Grandes Números**](https://es.wikipedia.org/wiki/Ley_de_los_grandes_n%C3%BAmeros) | A medida que crece el número de sorteos, las frecuencias observadas convergen a las probabilidades teóricas |
| [**Regresión a la Media**](https://es.wikipedia.org/wiki/Regresi%C3%B3n_a_la_media) | Los números infrarrepresentados recibirán más peso en la generación |
| [**Teorema Central del Límite**](https://es.wikipedia.org/wiki/Teorema_del_l%C3%ADmite_central) | La suma de 6 números sigue una distribución aproximadamente normal |
| [**Distribución Uniforme Discreta**](https://es.wikipedia.org/wiki/Distribuci%C3%B3n_uniforme_discreta) | En un sorteo justo, cada número tiene probabilidad 1/40 |
| [**Análisis de Clustering Espacial**](https://en.wikipedia.org/wiki/Spatial_analysis#Spatial_cluster_analysis) | Reglas de vecinos en grid y dispersión por filas/columnas |
| [**Prueba Chi-cuadrado**](https://es.wikipedia.org/wiki/Prueba_%CF%87%C2%B2) | Comparación de distribuciones observadas vs esperadas |

---

## Fuente de datos

Los datos históricos de sorteos se obtienen en tiempo real desde la web de [Lotoideas](https://www.lotoideas.com/eurodreams-resultados-historicos-de-todos-los-sorteos/). Agradecemos a su creador la recopilación y publicación de estos resultados de forma abierta.

---

## ⚠️ Juego Responsable

**El juego puede crear adicción.** Este generador no incrementa las posibilidades de ganar en ningún sorteo. Los resultados de cualquier lotería son **puramente aleatorios** y ningún análisis estadístico puede predecir el resultado de un sorteo futuro. Si decides jugar, hazlo siempre con moderación y dentro de tus posibilidades. Si lo necesitas, [PIDE AYUDA](https://pnsd.sanidad.gob.es/ciudadanos/informacion/otrasAdicciones/home.htm).

---

## Disclaimer

> Este proyecto es un **ejercicio realizado meramente por diversión** y con fines educativos. Se proporciona **"AS IS"** (tal cual), sin garantías de ningún tipo, expresas o implícitas. Los autores no se hacen responsables de ningún uso que se haga de esta herramienta. Publicado bajo la licencia más permisiva posible (Unlicense / dominio público).

---

## Créditos

- **Idea y concepto:** Luismi Sánchez
- **Código:** Claude Opus 4.6 (Anthropic) y DeepSeek V4 Flash
- **Stack:** Next.js 16 (React 19, TypeScript 5) + FastAPI (Python 3.14, scikit-learn)
