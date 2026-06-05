"""Model evaluation metrics for EuroDreams ML.

Provides:
- calculate_mae(): Mean Absolute Error
- distribution_distance(): Kolmogorov-Smirnov distance
"""

import numpy as np
from typing import List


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
