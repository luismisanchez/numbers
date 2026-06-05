# Quickstart: Predicción Temporal con ML

## Prerequisites

- `uv` installed (already available)
- Existing EuroDreams backend with historical data loaded:
  ```bash
  cd backend/
  uv run eurodreams load
  ```

## Predict Commands

### 1. Predicción Temporal (ML)

```bash
uv run eurodreams predict --method temporal
```

**Expected outcome**: Entrena modelo con walk-forward (con barra de progreso), predice 6 números + Número Sueño, reporta confianzas y comparación contra baseline.

```
🔮 Predicción Temporal (ML)
Números: [03, 15, 22, 25, 31, 38] | Confianza: 42% 38% 35% 33% 31% 28%
🌟 Sueño: 3
Walk-forward: 1.31 aciertos/sorteo | Baseline: 1.12
```

### 2. Predicción Clásica (Engine Frankenstein)

```bash
uv run eurodreams predict --method engine
```

**Expected outcome**: Genera combinación usando engine Frankenstein, reporta puntuación.

### 3. Comparativa

```bash
uv run eurodreams predict --compare
```

**Expected outcome**: Muestra ambas predicciones lado a lado.

### 4. Top N alternativas

```bash
uv run eurodreams predict --method temporal --top 5
```

**Expected outcome**: Muestra las 5 combinaciones mejor puntuadas por el modelo.

## Validation

```bash
# Forzar reentrenamiento (aunque los datos no hayan cambiado)
rm backend/eurodreams/models/temporal_model.pkl
uv run eurodreams predict --method temporal

# Ver progreso durante entrenamiento
# (debe mostrar barra tipo: ████████░░ 80%)
```

## Architecture Notes

- **Model persistence**: `backend/eurodreams/models/temporal_model.pkl`
- **Auto-retrain**: Se reentrena automáticamente si hay más sorteos que cuando se entrenó
- **Progress**: Siempre visible durante walk-forward (no hay timeout)
- **Disclaimer**: Incluido automáticamente en toda salida de `predict`

For details, see:
- [Data Model](data-model.md) — entity definitions
- [Contracts](contracts/) — CLI and library interface contracts
- [Research](research.md) — model architecture decisions
- [Plan](plan.md) — implementation overview
