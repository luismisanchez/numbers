"""Frankenstein rule scores as ML features.

Provides:
- compute_frankenstein_features(): Compute 9 individual rule scores + total
  for a given draw, for use as ML features.
"""

from typing import Any

from eurodreams.engine.generator import calculate_stats

# Ordered list of rule score keys as they appear in EuroDreamsStats.scores
# This determines the order in the feature vector.
RULE_KEYS = [
    "sum",
    "parity",
    "decades",
    "endings",
    "rows",
    "columns",
    "consecutiveness",
    "gaps",
    "neighbors",
]


def compute_frankenstein_features(numbers: list[int]) -> dict[str, float]:
    """Compute the 9 Frankenstein rule scores for a single draw.

    Args:
        numbers: List of 6 numbers (1-40). The dream number is ignored
                 for score computation since the engine works on 6 numbers.

    Returns:
        Dict with keys like score_sum, score_parity, ... score_total
        Values are the weighted score for each rule (0 to max_weight),
        and score_total is the sum of all weighted scores (0-42).
    """
    stats = calculate_stats(numbers)
    if stats is None:
        # Fallback: return zeros if stats can't be computed
        return {f"score_{k}": 0.0 for k in RULE_KEYS} | {"score_total": 0.0}

    result: dict[str, float] = {}
    for key in RULE_KEYS:
        rule_score = stats.scores.get(key)
        result[f"score_{key}"] = float(rule_score.weighted) if rule_score else 0.0

    result["score_total"] = float(stats.total_score)
    return result


def get_frankenstein_feature_count() -> int:
    """Return the number of Frankenstein features (10: 9 rules + total)."""
    return len(RULE_KEYS) + 1
