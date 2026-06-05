"""Model evaluation metrics for EuroDreams ML.

Provides:
- calculate_mae(): Mean Absolute Error
- distribution_distance(): Kolmogorov-Smirnov distance
- walk_forward_validation(): Temporal validation with baseline comparison
"""

import numpy as np
import pandas as pd
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Callable, Optional, List

from eurodreams.ml.train import build_temporal_features, train_temporal_model, _get_draw_numbers


@dataclass
class WalkForwardReport:
    """Result of walk-forward validation across historical draws."""
    n_draws: int = 0
    hits_per_draw: List[int] = field(default_factory=list)
    mean_hits: float = 0.0
    std_hits: float = 0.0
    baseline_mean_hits: float = 0.0
    improvement: float = 0.0
    mae: float = 0.0
    dist_distance: float = 0.0
    score_distribution: dict = field(default_factory=dict)


def calculate_mae(y_true: List[float], y_pred: List[float]) -> float:
    """Calculate Mean Absolute Error between true and predicted values.

    Args:
        y_true: Actual score values.
        y_pred: Predicted score values.

    Returns:
        Mean Absolute Error.
    """
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    return float(np.mean(np.abs(y_true - y_pred)))


def distribution_distance(y_true: List[float], y_pred: List[float]) -> float:
    """Calculate distribution distance between true and predicted score distributions.

    Uses Kolmogorov-Smirnov statistic (maximum absolute difference between
    cumulative distributions).

    Args:
        y_true: Actual score values.
        y_pred: Predicted score values.

    Returns:
        Distribution distance (0 = identical, higher = more different).
    """
    from scipy import stats

    y_true = np.array(y_true)
    y_pred = np.array(y_pred)

    # KS test statistic = maximum distance between CDFs
    ks_stat, _ = stats.ks_2samp(y_true, y_pred)
    return float(ks_stat)


def _get_most_frequent_numbers(df: pd.DataFrame, k: int = 6) -> list[int]:
    """Get the k most frequently occurring numbers in df."""
    counter: Counter[int] = Counter()
    for i in range(len(df)):
        for n in _get_draw_numbers(df, i):
            counter[n] += 1
    return [n for n, _ in counter.most_common(k)]


def _count_matches(predicted: np.ndarray, df: pd.DataFrame, idx: int) -> int:
    """Count how many of the top-6 predicted numbers match actual draw at idx."""
    # predicted is 40-element binary vector; top-6 by score (model hasn't been called with predict_proba here)
    top_6 = set(np.argsort(predicted)[-6:] + 1)  # indices 0-39 → numbers 1-40
    actual = set(_get_draw_numbers(df, idx))
    return len(top_6 & actual)


def walk_forward_validation(
    df: pd.DataFrame,
    on_progress: Optional[Callable[[int, int], None]] = None,
) -> WalkForwardReport:
    """Run walk-forward validation across all historical draws.

    For each t from min_train to N-1:
    - Train model on draws [0..t-1]
    - Predict draw t
    - Evaluate: count hits, compare with baseline (most frequent numbers)

    Also computes MAE and distribution distance between predicted and actual
    Frankenstein scores.

    Args:
        df: DataFrame of draws sorted chronologically.
        on_progress: Optional progress callback(current, total).

    Returns:
        WalkForwardReport with detailed metrics.
    """
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.ensemble import RandomForestClassifier
    from eurodreams.engine.generator import score_combo

    df_sorted = df.sort_values("draw_date").reset_index(drop=True)
    min_train = min(50, len(df_sorted) // 2)
    n_draws = len(df_sorted)
    n_numbers = 40
    n_total = n_draws - min_train

    # Precompute presence matrix
    presence = np.zeros((n_draws, n_numbers), dtype=np.int64)
    for t in range(n_draws):
        for n in _get_draw_numbers(df_sorted, t):
            presence[t, n - 1] = 1

    hits: list[int] = []
    baseline_hits_list: list[float] = []
    predicted_scores: list[float] = []
    actual_scores: list[float] = []
    cumulative_presence = np.zeros((n_draws, n_numbers), dtype=np.int64)
    for t in range(n_draws):
        if t == 0:
            cumulative_presence[t] = presence[t]
        else:
            cumulative_presence[t] = cumulative_presence[t - 1] + presence[t]

    for t in range(min_train, n_draws):
        if on_progress:
            on_progress(t - min_train + 1, n_total)

        train_mask = np.arange(t)

        # Build X_train, y_train for this fold
        X_train_list = []
        y_train_list = []
        for train_t in range(min_train, t):
            n_prev = train_t

            # Gaps
            gaps = np.full(n_numbers, float(n_prev), dtype=np.float64)
            for num_idx in range(n_numbers):
                for look_back in range(n_prev - 1, -1, -1):
                    if presence[look_back, num_idx]:
                        gaps[num_idx] = float(n_prev - 1 - look_back)
                        break

            cum = cumulative_presence[train_t - 1]

            total_counts = cum
            freq_all = total_counts / max(train_t, 1)

            start_10 = max(0, train_t - 10)
            count_10 = cum - (cumulative_presence[start_10 - 1] if start_10 > 0 else 0)
            freq_recent_10 = count_10 / max(train_t - start_10, 1)

            start_30 = max(0, train_t - 30)
            count_30 = cum - (cumulative_presence[start_30 - 1] if start_30 > 0 else 0)
            freq_recent_30 = count_30 / max(train_t - start_30, 1)

            autocorr_prev = 0.0
            if train_t >= 1:
                autocorr_prev = float(np.sum(presence[train_t - 1] & presence[train_t]))

            draw_idx = train_t / max(n_draws - 1, 1)

            X_train_list.append(np.concatenate([
                gaps, freq_recent_10, freq_recent_30, freq_all,
                [autocorr_prev, draw_idx],
            ]))
            y_train_list.append(presence[train_t])

        if not X_train_list:
            continue

        X_train = np.array(X_train_list, dtype=np.float64)
        y_train = np.array(y_train_list, dtype=np.int64)

        # Train model
        model = MultiOutputClassifier(
            RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)
        )
        model.fit(X_train, y_train)

        # Build test features (predict draw t)
        n_prev = t
        gaps_test = np.full(n_numbers, float(n_prev), dtype=np.float64)
        for num_idx in range(n_numbers):
            for look_back in range(n_prev - 1, -1, -1):
                if presence[look_back, num_idx]:
                    gaps_test[num_idx] = float(n_prev - 1 - look_back)
                    break

        cum_test = cumulative_presence[t - 1] if t > 0 else np.zeros(n_numbers)
        freq_all_test = cum_test / max(t, 1)

        start_10_test = max(0, t - 10)
        count_10_test = cum_test - (cumulative_presence[start_10_test - 1] if start_10_test > 0 else 0)
        freq_recent_10_test = count_10_test / max(t - start_10_test, 1)

        start_30_test = max(0, t - 30)
        count_30_test = cum_test - (cumulative_presence[start_30_test - 1] if start_30_test > 0 else 0)
        freq_recent_30_test = count_30_test / max(t - start_30_test, 1)

        autocorr_test = 0.0
        if t >= 1:
            autocorr_test = float(np.sum(presence[t - 1] & presence[t]))

        draw_idx_test = t / max(n_draws - 1, 1)

        X_test = np.array([np.concatenate([
            gaps_test, freq_recent_10_test, freq_recent_30_test, freq_all_test,
            [autocorr_test, draw_idx_test],
        ])], dtype=np.float64)

        y_pred = model.predict(X_test)[0]
        hits.append(_count_matches(y_pred, df_sorted, t))

        # Baseline
        # Count frequencies in training data
        baseline_counter: Counter[int] = Counter()
        for tt in range(t):
            for n in _get_draw_numbers(df_sorted, tt):
                baseline_counter[n] += 1
        baseline_top = [n for n, _ in baseline_counter.most_common(6)]
        actual_nums = set(_get_draw_numbers(df_sorted, t))
        baseline_hits_list.append(len(set(baseline_top) & actual_nums))

        # Scores for MAE/distribution
        actual_scores.append(float(score_combo(_get_draw_numbers(df_sorted, t))))
        predicted_nums = np.argsort(y_pred)[-6:] + 1
        predicted_scores.append(float(score_combo(list(predicted_nums))))

    mean_hits = float(np.mean(hits)) if hits else 0.0
    std_hits = float(np.std(hits)) if hits else 0.0
    baseline_mean = float(np.mean(baseline_hits_list)) if baseline_hits_list else 0.0
    mae_val = calculate_mae(actual_scores, predicted_scores) if actual_scores else 0.0
    dist_val = distribution_distance(actual_scores, predicted_scores) if len(actual_scores) > 1 else 0.0

    score_dist = dict(Counter(hits))

    return WalkForwardReport(
        n_draws=len(hits),
        hits_per_draw=hits,
        mean_hits=mean_hits,
        std_hits=std_hits,
        baseline_mean_hits=baseline_mean,
        improvement=mean_hits - baseline_mean,
        mae=mae_val,
        dist_distance=dist_val,
        score_distribution=score_dist,
    )
