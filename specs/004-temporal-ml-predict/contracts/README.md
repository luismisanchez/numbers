# Contracts: Predicción Temporal con ML

## CLI Command Interface

### eurodreams predict

Predice la combinación más probable para el próximo sorteo.

```bash
# Método temporal (ML con walk-forward)
uv run eurodreams predict --method temporal

# Método clásico (engine Frankenstein)
uv run eurodreams predict --method engine

# Comparar ambos métodos
uv run eurodreams predict --compare

# Mostrar top 5 alternativas
uv run eurodreams predict --method temporal --top 5

# Umbral mínimo de mejora sobre baseline
uv run eurodreams predict --method temporal --min-improvement 0.3
```

**Expected outcome (temporal)**:
```
🔮 Predicción Temporal (ML)
==================================================
Modelo entrenado con 270 sorteos | Walk-forward: 1.31 aciertos/sorteo (σ=0.92)
vs. Baseline (frecuencia histórica): 1.12 aciertos/sorteo
Mejora: +0.19 (mínimo requerido: 0.50 — ⚠ por debajo del umbral)

Combinación predicha:
  Números: [03, 15, 22, 25, 31, 38]
  Confianza: 42% 38% 35% 33% 31% 28%
🌟 Número Sueño: 3 (confianza: 21.9%)

Progreso del entrenamiento: ████████████ 100% (200/200 iteraciones)

⚠ Esta herramienta es educativa. La lotería es un juego de azar.
```

## Python Library Interface

### eurodreams.ml.predict

```python
def predict_combination(
    model: MultiOutputClassifier,
    df: pd.DataFrame,
    method: str = "temporal",
    top_n: int = 1,
) -> list[PredictedCombination]:
    """Predict the next draw combination.

    Args:
        model: Trained MultiOutputClassifier.
        df: DataFrame of historical draws (sorted by date).
        method: "temporal" or "engine".
        top_n: Number of alternative combinations to return.

    Returns:
        List of predicted combinations with confidence scores.
    """

def predict_dream(
    df: pd.DataFrame,
) -> tuple[int, float]:
    """Predict the dream number based on historical frequency.

    Args:
        df: DataFrame of historical draws.

    Returns:
        Tuple of (dream_number, confidence).
    """
```

### eurodreams.ml.train (temporal features)

```python
def build_temporal_features(
    df: pd.DataFrame,
    target_idx: int,
) -> np.ndarray:
    """Build temporal feature vector for predicting draw at target_idx.

    Features: gaps[40], freq_recent_10[40], freq_recent_30[40],
              freq_all[40], autocorr_prev, draw_idx
    Total: 162 features.

    Args:
        df: DataFrame of all historical draws.
        target_idx: Index of the draw to predict.

    Returns:
        Feature vector of shape (162,).
    """

def train_temporal_model(
    df: pd.DataFrame,
    on_progress: Callable[[int, int], None] | None = None,
) -> MultiOutputClassifier:
    """Train a temporal prediction model with walk-forward validation.

    Args:
        df: DataFrame of historical draws.
        on_progress: Optional callback(current_step, total_steps) for progress.

    Returns:
        Trained MultiOutputClassifier.
    """
```

### eurodreams.ml.evaluate

```python
def walk_forward_validation(
    df: pd.DataFrame,
    on_progress: Callable[[int, int], None] | None = None,
) -> WalkForwardReport:
    """Run walk-forward validation across all historical draws.

    For each t from 50 to N-1: train on [0..t-1], predict t, evaluate.

    Args:
        df: DataFrame of draws sorted by date.
        on_progress: Optional progress callback.

    Returns:
        WalkForwardReport with mean hits, std, baseline comparison.
    """
```
