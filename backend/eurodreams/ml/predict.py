"""Prediction module for EuroDreams temporal ML model.

Provides:
- predict_combination(): Predict the next draw using temporal or engine method
- predict_dream(): Predict dream number based on historical frequency
"""

import json
import os
import warnings

import numpy as np
import pandas as pd
from typing import Any, Optional

from eurodreams.data.loader import load_history, DataError
from eurodreams.ml.persistence import save_model, load_model, load_model_version_info
from eurodreams.ml.train import train_temporal_model, _get_draw_numbers
from eurodreams.ml.evaluate import (
    walk_forward_validation, ComparisonReport, run_comparison,
)
from eurodreams.engine.generator import generate_frankenstein, score_combo, generate_dream
from eurodreams.engine.weights import calculate_number_weights, weighted_random_number

MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "temporal_model.pkl"
)

COMPARISON_RESULT_PATH = os.path.join(
    os.path.dirname(MODEL_PATH), "comparison_result.json"
)

# Suppress sklearn parallel backend warnings (cosmetic — no functional impact)
warnings.filterwarnings(
    "ignore",
    message="`sklearn.utils.parallel.delayed` should be used",
    category=UserWarning,
    module="sklearn",
)


def _needs_retrain(df: pd.DataFrame) -> bool:
    """Check if model needs retraining based on draw count."""
    info = load_model_version_info(MODEL_PATH)
    if info is None:
        return True
    saved_draws = info.get("n_draws", 0)
    return len(df) != saved_draws


def _get_provenance_info() -> dict[str, str]:
    """Get provenance info from the database."""
    import sqlite3
    db_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "data", "eurodreams.db"
    )
    if not os.path.exists(db_path):
        return {}
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.execute(
            "SELECT source_url, retrieved_at, parser_version FROM provenance ORDER BY id DESC LIMIT 1"
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            return {"source_url": row[0], "retrieved_at": row[1], "parser_version": row[2]}
    except Exception:
        pass
    return {}


def predict_combination(
    method: str = "temporal",
    top_n: int = 1,
    min_improvement: float = 0.5,
    on_progress: Optional[callable] = None,
) -> tuple[list[dict[str, Any]], Any]:
    """Predict the next draw combination.

    Args:
        method: "temporal" for ML-based prediction, "engine" for Frankenstein.
        top_n: Number of alternative combinations to return.
        min_improvement: Minimum improvement over baseline to report warning.
        on_progress: Optional callback(current, total) for training progress.

    Returns:
        Tuple of (results, report) where:
        - results: List of dicts with keys: numbers, confidence, method, total_score
        - report: WalkForwardReport or None (for engine method)

    Raises:
        DataError: If database is missing or has insufficient data.
    """
    if method == "engine":
        return _predict_engine(top_n), None

    # Temporal method
    df = load_history()

    if len(df) < 50:
        raise DataError(
            f"Solo hay {len(df)} sorteos en la base de datos. "
            "Se necesitan al menos 50 sorteos para una predicción temporal fiable."
        )

    df_sorted = df.sort_values("draw_date").reset_index(drop=True)

    # Check if retrain is needed
    if _needs_retrain(df_sorted):
        if on_progress:
            on_progress(0, 1)

        # Run comparison to determine which model performs better
        comparison = run_comparison(df_sorted, n_jobs=4, on_progress=on_progress)

        if comparison.winner == "frankenstein":
            if on_progress:
                print("\n✅ Frankenstein features improve mean_hits by "
                      f"{comparison.mean_hits_diff:.4f}. Deploying enriched model.")
            model = train_temporal_model(df_sorted, on_progress=on_progress,
                                          use_frankenstein=True)
            report = comparison.with_frankenstein
        else:
            if on_progress:
                if comparison.winner == "baseline":
                    print(f"\nℹ️ Frankenstein features do not improve "
                          f"(diff={comparison.mean_hits_diff:.4f}). Keeping baseline.")
                else:
                    print("\nℹ️ Tie. Keeping baseline model.")
            model = train_temporal_model(df_sorted, on_progress=on_progress,
                                          use_frankenstein=False)
            report = comparison.without_frankenstein

        save_model((model, report), MODEL_PATH)

        # Persist comparison result so we don't repeat it
        try:
            os.makedirs(os.path.dirname(COMPARISON_RESULT_PATH), exist_ok=True)
            with open(COMPARISON_RESULT_PATH, "w") as f:
                json.dump({
                    "winner": comparison.winner,
                    "mean_hits_diff": comparison.mean_hits_diff,
                    "with_frankenstein_mean_hits": comparison.with_frankenstein.mean_hits,
                    "without_frankenstein_mean_hits": comparison.without_frankenstein.mean_hits,
                }, f, indent=2)
        except OSError:
            pass  # best effort
    else:
        try:
            model, report = load_model(MODEL_PATH)  # tuple (model, report)
        except (TypeError, ValueError, EOFError):
            # Backward compat: old model was just the model, no report
            if on_progress:
                print("\n📊 Ejecutando validación walk-forward por primera vez...")
            model = load_model(MODEL_PATH)
            report = walk_forward_validation(df_sorted, on_progress=on_progress, n_jobs=4)
            save_model((model, report), MODEL_PATH)

    # Build features for the next draw using fast vectorized approach
    # Use ALL known draws to predict draw N+1 (which hasn't happened yet)
    n_draws = len(df_sorted)
    n_numbers = 40
    # Precompute presence matrix
    presence = np.zeros((n_draws, n_numbers), dtype=np.int64)
    for t in range(n_draws):
        for n in _get_draw_numbers(df_sorted, t):
            presence[t, n - 1] = 1
    cumulative = np.cumsum(presence, axis=0)

    # Build features using ALL draws (n_prev = n_draws) to predict the next unseen draw
    n_prev = n_draws

    gaps = np.full(n_numbers, float(n_prev), dtype=np.float64)
    for num_idx in range(n_numbers):
        for look_back in range(n_prev - 1, -1, -1):
            if presence[look_back, num_idx]:
                gaps[num_idx] = float(n_prev - 1 - look_back)
                break

    cum = cumulative[n_prev - 1] if n_prev > 0 else np.zeros(n_numbers)
    freq_all = cum / max(n_prev, 1)

    start_10 = max(0, n_prev - 10)
    count_10 = cum - (cumulative[start_10 - 1] if start_10 > 0 else 0)
    freq_recent_10 = count_10 / max(n_prev - start_10, 1)

    start_30 = max(0, n_prev - 30)
    count_30 = cum - (cumulative[start_30 - 1] if start_30 > 0 else 0)
    freq_recent_30 = count_30 / max(n_prev - start_30, 1)

    autocorr = 0.0
    # Autocorrelation between last two known draws
    if n_prev >= 2:
        autocorr = float(np.sum(presence[n_prev - 2] & presence[n_prev - 1]))

    draw_idx = 1.0  # Latest possible draw index

    X_pred = np.array([np.concatenate([
        gaps, freq_recent_10, freq_recent_30, freq_all,
        [autocorr, draw_idx],
    ])], dtype=np.float64)

    # Get probabilities
    proba_list = model.predict_proba(X_pred)  # list of 40 arrays, each shape (1, 2)
    probabilities = np.array([p[0][1] for p in proba_list])  # prob of class 1 per number

    # Select top-N combinations via sampling + Frankenstein filter
    # Generate 10 candidates, let the engine filter pick the best one
    N_SAMPLE = 10
    candidates = []
    for _ in range(N_SAMPLE * 5):  # generate more, keep top
        nums = set()
        while len(nums) < 6:
            r = np.random.random()
            cumsum = np.cumsum(probabilities)
            cumsum = cumsum / cumsum[-1]
            idx = np.searchsorted(cumsum, r)
            if 0 <= idx < 40:
                nums.add(int(idx + 1))
        arr = sorted(nums)
        conf = [float(probabilities[n - 1]) for n in arr]
        candidates.append({"numbers": arr, "confidence": conf, "method": "temporal"})

    # Sort by mean confidence, keep top N_SAMPLE
    candidates.sort(key=lambda c: -float(np.mean(c["confidence"])))
    results = candidates[:N_SAMPLE]

    # Apply Frankenstein filter: select the best candidate by engine score
    selected = _apply_frankenstein_filter(results)
    results = [selected]

    return results, report


def _predict_engine(top_n: int = 1) -> list[dict[str, Any]]:
    """Predict using the classic Frankenstein engine."""
    results = []
    for _ in range(top_n):
        combo = generate_frankenstein(50000)
        score = score_combo(combo)
        results.append({
            "numbers": combo,
            "confidence": [],
            "method": "engine",
            "total_score": score,
        })
    return results


def _apply_frankenstein_filter(candidates: list[dict]) -> dict:
    """Select the best candidate using Frankenstein engine scores.

    For each candidate, computes score_combo (0-42) and filters by
    ideal zone (25-35). Selects the candidate with the highest score;
    in case of tie, the one with the highest mean confidence.
    If no candidate is in the ideal zone, uses the one with the
    highest score among all.

    Args:
        candidates: List of dicts with 'numbers' and 'confidence'.

    Returns:
        The selected candidate dict.
    """
    if not candidates:
        return candidates[0]

    scored = []
    for c in candidates:
        total = score_combo(c["numbers"])
        mean_conf = float(np.mean(c["confidence"])) if c.get("confidence") else 0.0
        scored.append((c, total, mean_conf))

    # Filter: ideal zone 25-35
    ideal = [s for s in scored if 25 <= s[1] <= 35]

    if ideal:
        # Pick highest score, then highest confidence
        ideal.sort(key=lambda x: (-x[1], -x[2]))
        return ideal[0][0]
    else:
        # Fallback: highest score among all
        scored.sort(key=lambda x: (-x[1], -x[2]))
        return scored[0][0]


def predict_dream(df: Optional[pd.DataFrame] = None) -> tuple[int, float]:
    """Predict the dream number based on historical frequency.

    Args:
        df: Optional DataFrame. Loads from DB if not provided.

    Returns:
        Tuple of (dream_number, confidence).
    """
    if df is None:
        df = load_history()

    # Frequency-based prediction
    dream_counts = {}
    for i in range(1, 6):
        dream_counts[i] = int((df["dream"] == i).sum())

    total = sum(dream_counts.values())
    if total == 0:
        return 3, 0.2  # default fallback

    best_dream = max(dream_counts, key=dream_counts.get)
    confidence = dream_counts[best_dream] / total
    return best_dream, confidence


def get_walk_forward_report(
    on_progress: Optional[callable] = None,
) -> Any:
    """Run walk-forward validation and return report."""
    from eurodreams.ml.evaluate import walk_forward_validation as wfv

    df = load_history()
    df_sorted = df.sort_values("draw_date").reset_index(drop=True)
    return wfv(df_sorted, on_progress=on_progress)
