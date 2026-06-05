"""ML model training module for EuroDreams.

Provides:
- train_test_split_temporal(): Chronological train/test split
- train_model(): Train sklearn Random Forest on historical patterns
- _build_features(): Feature engineering for ML
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from typing import Tuple, Any

from eurodreams.engine.generator import score_combo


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
