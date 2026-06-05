"""Adaptive number weights for EuroDreams generation.

Implements calculateNumberWeights() and weightedRandomNumber()
that bias selection toward historically underrepresented numbers.
"""

import math
import random
from typing import List, Optional


def calculate_number_weights(
    frequencies: dict[int, int],
    total_draws: int,
    smoothing: float = 0.5,
) -> List[float]:
    """Calculate selection weights for each number [1-40] based on historical frequency.

    Uses soft regression to the mean: underrepresented numbers get more weight.

    Formula: weight = (expected_frequency / actual_frequency) ^ smoothing
    With caps [0.5, 2.0] to avoid extremes.

    Args:
        frequencies: Dict mapping number (1-40) to its occurrence count.
        total_draws: Total number of historical draws.
        smoothing: Smoothing exponent (default 0.5).

    Returns:
        List of 40 weights (index 0 = number 1, index 39 = number 40).
    """
    expected_freq = (total_draws * 6) / 40.0
    weights: List[float] = []

    for n in range(1, 41):
        actual = frequencies.get(n, 0)
        if actual == 0:
            weights.append(2.0)  # Max weight if never drawn
        else:
            # ratio > 1 → cold number (under-represented) → more weight
            # ratio < 1 → hot number (over-represented) → less weight
            ratio = expected_freq / actual
            weight = math.pow(ratio, smoothing)
            weights.append(max(0.5, min(2.0, weight)))  # Clamp [0.5, 2.0]

    return weights


def weighted_random_number(weights: List[float]) -> int:
    """Select a random number from [1-40] using a weighted roulette wheel.

    Args:
        weights: List of 40 weights (index 0 = number 1, etc.).

    Returns:
        A number between 1 and 40, inclusive.
    """
    total = sum(weights)
    rand = random.random() * total

    for i in range(40):
        rand -= weights[i]
        if rand <= 0:
            return i + 1

    return 40  # Fallback (shouldn't reach here due to floating point)
