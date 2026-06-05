"""ML model training module for EuroDreams.

Provides:
- train_test_split_temporal(): Chronological train/test split
- train_model(): Train sklearn Random Forest on historical patterns
- _build_features(): Feature engineering for ML
- build_temporal_features(): Temporal feature engineering for prediction
- train_temporal_model(): Train MultiOutputClassifier for next-draw prediction
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.multioutput import MultiOutputClassifier
from typing import Any, Callable, Optional, Tuple

from eurodreams.engine.generator import score_combo
from eurodreams.ml.frankenstein_features import (
    compute_frankenstein_features,
    get_frankenstein_feature_count,
)


def train_test_split_temporal(
    df: pd.DataFrame, test_size: float = 0.2
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Split draws by chronological order.

    The earliest `1 - test_size` proportion goes to training,
    the latest `test_size` proportion goes to testing.

    Args:
        df: DataFrame from load_history() (must be sorted by date).
        test_size: Proportion of data to use for testing (default: 0.2).

    Returns:
        Tuple of (train_df, test_df).
    """
    # Ensure chronological order
    df = df.sort_values("draw_date").reset_index(drop=True)

    split_idx = int(len(df) * (1 - test_size))
    train_df = df.iloc[:split_idx].copy()
    test_df = df.iloc[split_idx:].copy()

    return train_df, test_df


def _build_features(df: pd.DataFrame) -> np.ndarray:
    """Build feature matrix from draw history.

    Features:
    - n1 through n6 (the drawn numbers)
    - sum of numbers
    - number of even numbers
    - unique endings (last digit)
    - unique rows
    - neighbor pairs
    - gaps statistics

    Args:
        df: DataFrame with columns n1..n6.

    Returns:
        NumPy array of features.
    """
    nums = df[["n1", "n2", "n3", "n4", "n5", "n6"]].values

    features = []
    for row in nums:
        s = int(np.sum(row))
        evens = int(np.sum(row % 2 == 0))
        endings = len(set(n % 10 for n in row))
        rows = len(set((n - 1) // 5 + 1 for n in row))

        # Neighbors
        neighbors = 0
        for i in range(6):
            for j in range(i + 1, 6):
                row_a = (row[i] - 1) // 5
                col_a = (row[i] - 1) % 5
                row_b = (row[j] - 1) // 5
                col_b = (row[j] - 1) % 5
                dr = abs(row_a - row_b)
                dc = abs(col_a - col_b)
                if dr <= 1 and dc <= 1 and not (dr == 0 and dc == 0):
                    neighbors += 1

        # Gaps
        sorted_row = sorted(row)
        gaps = [sorted_row[j + 1] - sorted_row[j] for j in range(5)]
        mean_gap = float(np.mean(gaps)) if gaps else 0.0
        max_gap = int(np.max(gaps)) if gaps else 0

        features.append([
            float(row[0]), float(row[1]), float(row[2]),
            float(row[3]), float(row[4]), float(row[5]),
            float(s), float(evens), float(endings),
            float(rows), float(neighbors),
            mean_gap, float(max_gap),
        ])

    return np.array(features)


def train_model(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    model_type: str = "random_forest",
) -> Tuple[Any, np.ndarray, np.ndarray, np.ndarray]:
    """Train a model on historical patterns.

    The target variable is the Frankenstein score of each draw.

    Args:
        train_df: Training data (chronological first 80%).
        test_df: Test data (chronological last 20%).
        model_type: Type of model. Currently only "random_forest".

    Returns:
        Tuple of (trained_model, y_train, y_test, y_pred).
    """
    # Build features
    X_train = _build_features(train_df)
    X_test = _build_features(test_df)

    # Target: Frankenstein score for each draw
    y_train = np.array([
        score_combo([train_df.iloc[i][f"n{j}"] for j in range(1, 7)])
        for i in range(len(train_df))
    ])
    y_test = np.array([
        score_combo([test_df.iloc[i][f"n{j}"] for j in range(1, 7)])
        for i in range(len(test_df))
    ])

    # Train model
    if model_type == "random_forest":
        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1,
        )
    else:
        raise ValueError(f"Unknown model type: {model_type}")

    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    return model, y_train, y_test, y_pred


def _get_draw_numbers(df: pd.DataFrame, idx: int) -> list[int]:
    """Extract the 6 numbers from a draw at position idx."""
    return [int(df.iloc[idx][f"n{i}"]) for i in range(1, 7)]


def _draw_contains(df: pd.DataFrame, idx: int, n: int) -> bool:
    """Check if draw at idx contains number n."""
    return n in _get_draw_numbers(df, idx)


def _count_neighbors(arr: list[int]) -> int:
    """Count physical grid neighbor pairs in a combination."""
    pairs = 0
    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            ra, ca = (arr[i] - 1) // 5, (arr[i] - 1) % 5
            rb, cb = (arr[j] - 1) // 5, (arr[j] - 1) % 5
            dr, dc = abs(ra - rb), abs(ca - cb)
            if dr <= 1 and dc <= 1 and not (dr == 0 and dc == 0):
                pairs += 1
    return pairs


def build_temporal_features(df: pd.DataFrame, target_idx: int) -> np.ndarray:
    """Build temporal feature vector for predicting draw at target_idx.

    Features (162 total):
    - gaps[40]: draws since each number last appeared
    - freq_recent_10[40]: frequency in last 10 draws
    - freq_recent_30[40]: frequency in last 30 draws
    - freq_all[40]: total historical frequency
    - autocorr_prev: numbers repeated from previous draw
    - draw_idx: sequential index normalized [0, 1]

    Args:
        df: DataFrame of all draws sorted chronologically.
        target_idx: Index of the draw to predict.

    Returns:
        Feature vector of shape (162,).
    """
    prev_df = df.iloc[:target_idx]  # all draws before target
    n_prev = len(prev_df)
    n_all = len(df)

    gaps: list[float] = []
    freq_recent_10: list[float] = []
    freq_recent_30: list[float] = []
    freq_all: list[float] = []

    for n in range(1, 41):
        # Gap: draws since n last appeared
        gap = n_prev
        for i in range(n_prev - 1, -1, -1):
            if _draw_contains(prev_df, i, n):
                gap = n_prev - 1 - i
                break
        gaps.append(float(gap))

        # Frequency in last 10
        window_10 = prev_df.tail(10) if n_prev >= 10 else prev_df
        recent_10 = sum(1 for i in range(len(window_10)) if _draw_contains(window_10, i, n))
        freq_recent_10.append(recent_10 / max(len(window_10), 1))

        # Frequency in last 30
        window_30 = prev_df.tail(30) if n_prev >= 30 else prev_df
        recent_30 = sum(1 for i in range(len(window_30)) if _draw_contains(window_30, i, n))
        freq_recent_30.append(recent_30 / max(len(window_30), 1))

        # Total historical frequency (count all occurrences)
        total_count = sum(1 for i in range(n_prev) if _draw_contains(prev_df, i, n))
        freq_all.append(total_count / max(n_prev, 1))

    # Autocorrelation: numbers repeated from draw target_idx-1 to target_idx
    autocorr_prev = 0.0
    if target_idx >= 1:
        prev_nums = set(_get_draw_numbers(df, target_idx - 1))
        curr_nums = set(_get_draw_numbers(df, target_idx))
        autocorr_prev = float(len(prev_nums & curr_nums))

    # Draw index normalized
    draw_idx = target_idx / max(n_all - 1, 1)

    features = gaps + freq_recent_10 + freq_recent_30 + freq_all + [autocorr_prev, draw_idx]
    return np.array(features, dtype=np.float64)


def _build_temporal_training_data(
    df: pd.DataFrame, min_train: int = 50,
    use_frankenstein: bool = True,
) -> Tuple[np.ndarray, np.ndarray]:
    """Build temporal feature matrix and target labels for all samples.

    For each t from min_train to len(df)-1:
    - X: build_temporal_features(df, t)
    - y: binary vector [40] where 1 indicates number appears in draw t

    When use_frankenstein=True, appends 10 Frankenstein rule scores
    (9 individual rules + total) to each feature vector.

    Returns:
        Tuple of (X_matrix, y_matrix).
    """
    n_draws = len(df)
    n_numbers = 40

    # Precompute per-draw number presence for fast lookup
    # presence[t][n] = 1 if number n appears in draw t
    presence = np.zeros((n_draws, n_numbers), dtype=np.int64)
    for t in range(n_draws):
        for n in _get_draw_numbers(df, t):
            presence[t, n - 1] = 1

    X_list: list[np.ndarray] = []
    y_list: list[np.ndarray] = []

    for t in range(min_train, n_draws):
        n_prev = t

        # Gaps: for each number, find most recent appearance before t
        gaps = np.full(n_numbers, float(n_prev), dtype=np.float64)
        for num_idx in range(n_numbers):
            for look_back in range(n_prev - 1, -1, -1):
                if presence[look_back, num_idx]:
                    gaps[num_idx] = float(n_prev - 1 - look_back)
                    break

        # Frequency features using cumulative sums
        cum_presence = np.cumsum(presence[:t], axis=0)

        # freq_all
        total_counts = cum_presence[-1] if t > 0 else np.zeros(n_numbers)
        freq_all = total_counts / max(t, 1)

        # freq_recent_10
        start_10 = max(0, t - 10)
        count_10 = cum_presence[t - 1] - (cum_presence[start_10 - 1] if start_10 > 0 else 0)
        freq_recent_10 = count_10 / max(t - start_10, 1)

        # freq_recent_30
        start_30 = max(0, t - 30)
        count_30 = cum_presence[t - 1] - (cum_presence[start_30 - 1] if start_30 > 0 else 0)
        freq_recent_30 = count_30 / max(t - start_30, 1)

        # Autocorrelation
        autocorr_prev = 0.0
        if t >= 1:
            prev_mask = presence[t - 1]
            curr_mask = presence[t]
            autocorr_prev = float(np.sum(prev_mask & curr_mask))

        # Draw index
        draw_idx = t / max(n_draws - 1, 1)

        # Base feature vector
        features = [gaps, freq_recent_10, freq_recent_30, freq_all,
                     [autocorr_prev, draw_idx]]

        # Append Frankenstein rule scores
        if use_frankenstein:
            draw_numbers = _get_draw_numbers(df, t)
            fk_scores = compute_frankenstein_features(draw_numbers)
            fk_array = np.array(
                [fk_scores.get(f"score_{k}", 0.0) for k in
                 ["sum", "parity", "decades", "endings", "rows",
                  "columns", "consecutiveness", "gaps", "neighbors"]]
                + [fk_scores.get("score_total", 0.0)],
                dtype=np.float64,
            )
            features.append(fk_array)

        X_list.append(np.concatenate(features))

        # Target: presence of each number in draw t
        y_list.append(presence[t])

    return np.array(X_list, dtype=np.float64), np.array(y_list, dtype=np.int64)


def train_temporal_model(
    df: pd.DataFrame,
    on_progress: Optional[Callable[[int, int], None]] = None,
    use_frankenstein: bool = True,
) -> MultiOutputClassifier:
    """Train a MultiOutputClassifier for next-draw prediction.

    Uses ALL available data (not walk-forward — that is walk_forward_validation).
    The model stores n_draws_ as an attribute for version detection.

    Args:
        df: DataFrame of draws sorted chronologically.
        on_progress: Optional callback(current_step, total_steps).

    Returns:
        Trained MultiOutputClassifier.
    """
    df_sorted = df.sort_values("draw_date").reset_index(drop=True)
    min_train = min(50, len(df_sorted) // 2)

    total = len(df_sorted)
    if on_progress:
        on_progress(0, total)

    X, y = _build_temporal_training_data(df_sorted, min_train=min_train,
                                          use_frankenstein=use_frankenstein)

    if on_progress:
        on_progress(total // 2, total)

    model = MultiOutputClassifier(
        RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, n_jobs=1),
        n_jobs=-1,  # parallelize 40 outputs across all cores
    )
    model.fit(X, y)
    model.n_draws_ = len(df_sorted)

    if on_progress:
        on_progress(total, total)

    return model
