"""Combination scoring and generation for the Frankenstein engine.

Provides:
- scoreCombo(): Quick scoring of a 6-number combination
- calculateStats(): Detailed per-rule breakdown (like JS calculateStats())
- generateFrankenstein(): Generate combinations in the realistic zone
- generateDream(): Generate a dream number (1-5)
- calculateHits(): Count matching numbers between two combinations
"""

import math
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from eurodreams.engine.rules import (
    RULE_WEIGHTS,
    RuleScore,
    eval_sum,
    eval_parity,
    eval_decades,
    eval_consecutiveness,
    eval_endings,
    eval_columns,
    eval_rows,
    eval_gaps,
    eval_neighbors,
    count_neighbor_pairs,
)
from eurodreams.engine.weights import calculate_number_weights, weighted_random_number


@dataclass
class EuroDreamsStats:
    """Detailed statistics for a single combination."""
    sum: int = 0
    evens: int = 0
    odds: int = 0
    decade_pattern: str = ""
    consec_count: int = 0
    unique_endings: int = 0
    col_pattern: str = ""
    unique_rows: int = 0
    mean_gap: float = 0.0
    max_gap: int = 0
    neighbor_pairs: int = 0
    scores: dict = field(default_factory=dict)
    total_score: int = 0


def score_combo(arr: List[int]) -> int:
    """Evaluate all 9 rules, return weighted total score (0-42).

    This is the fast scoring function used during generation.
    """
    score = 0

    # 1. Sum (×1)
    total = sum(arr)
    if 110 <= total <= 136:
        score += 2 * RULE_WEIGHTS["sum"]
    elif 100 <= total <= 145:
        score += 1 * RULE_WEIGHTS["sum"]

    # 2. Parity (×2)
    evens = sum(1 for n in arr if n % 2 == 0)
    if evens == 3:
        score += 2 * RULE_WEIGHTS["parity"]
    elif evens in (2, 4):
        score += 1 * RULE_WEIGHTS["parity"]

    # 3. Decades (×3)
    decades = [0, 0, 0, 0]
    for n in arr:
        if n <= 10:
            decades[0] += 1
        elif n <= 20:
            decades[1] += 1
        elif n <= 30:
            decades[2] += 1
        else:
            decades[3] += 1
    decades.sort(reverse=True)
    d0, d1, d2, d3 = decades[0], decades[1], decades[2], decades[3]
    if d0 == 2 and d1 == 2 and d2 == 1 and d3 == 1:
        score += 2 * RULE_WEIGHTS["decades"]
    elif (d0 == 3 and d1 == 2 and d2 == 1 and d3 == 0) or \
         (d0 == 3 and d1 == 1 and d2 == 1 and d3 == 1) or \
         (d0 == 2 and d1 == 2 and d2 == 2 and d3 == 0):
        score += 1 * RULE_WEIGHTS["decades"]

    # 4. Consecutiveness (×2)
    consec_count = sum(1 for j in range(5) if arr[j + 1] == arr[j] + 1)
    if consec_count == 0:
        score += 2 * RULE_WEIGHTS["consecutiveness"]
    elif consec_count == 1:
        score += 1 * RULE_WEIGHTS["consecutiveness"]

    # 5. Endings (×2)
    unique_endings = len({n % 10 for n in arr})
    if unique_endings == 5:
        score += 2 * RULE_WEIGHTS["endings"]
    elif unique_endings in (4, 6):
        score += 1 * RULE_WEIGHTS["endings"]

    # 6. Columns (×2)
    col_counts = [0] * 6
    for n in arr:
        c = (n - 1) % 5 + 1
        col_counts[c] += 1
    cols = [c for c in col_counts[1:] if c > 0]
    cols.sort()
    clen = len(cols)
    if clen == 4 and cols[0] == 1 and cols[1] == 1 and cols[2] == 2 and cols[3] == 2:
        score += 2 * RULE_WEIGHTS["columns"]
    elif (clen == 3 and cols[0] == 1 and cols[1] == 2 and cols[2] == 3) or \
         (clen == 5 and cols[0] == 1 and cols[1] == 1 and cols[2] == 1 and cols[3] == 1 and cols[4] == 2):
        score += 1 * RULE_WEIGHTS["columns"]

    # 7. Rows (×3)
    unique_rows = len({(n - 1) // 5 + 1 for n in arr})
    if unique_rows == 5:
        score += 2 * RULE_WEIGHTS["rows"]
    elif unique_rows in (4, 6):
        score += 1 * RULE_WEIGHTS["rows"]

    # 8. Gaps (×3)
    total_gap = 0
    max_gap = 0
    for j in range(5):
        gap = arr[j + 1] - arr[j]
        total_gap += gap
        if gap > max_gap:
            max_gap = gap
    mean_gap = total_gap / 5.0
    if 5 <= mean_gap <= 10 and max_gap <= 15:
        score += 2 * RULE_WEIGHTS["gaps"]
    elif 4 <= mean_gap <= 12 and max_gap <= 20:
        score += 1 * RULE_WEIGHTS["gaps"]

    # 9. Grid neighbors (×2)
    neighbor_pairs = count_neighbor_pairs(arr)
    if neighbor_pairs <= 2:
        score += 2 * RULE_WEIGHTS["neighbors"]
    elif neighbor_pairs == 3:
        score += 1 * RULE_WEIGHTS["neighbors"]

    return score


def calculate_hits(combo: List[int], target: List[int]) -> int:
    """Count how many numbers from combo appear in target.

    Args:
        combo: Generated combination.
        target: Actual draw numbers.

    Returns:
        Number of matching numbers (0-6).
    """
    return sum(1 for n in combo if n in target)


def _make_score(pts: int, weight: int) -> RuleScore:
    """Helper to create a RuleScore with computed weighted fields."""
    return RuleScore(points=pts, weight=weight)


def calculate_stats(arr: List[int]) -> Optional[EuroDreamsStats]:
    """Calculate detailed per-rule breakdown (like JS calculateStats()).

    Args:
        arr: List of 6 numbers.

    Returns:
        EuroDreamsStats with full breakdown, or None if arr is empty.
    """
    if not arr:
        return None

    # Raw values
    total = sum(arr)
    evens = sum(1 for n in arr if n % 2 == 0)

    decades = [0, 0, 0, 0]
    for n in arr:
        if n <= 10:
            decades[0] += 1
        elif n <= 20:
            decades[1] += 1
        elif n <= 30:
            decades[2] += 1
        else:
            decades[3] += 1
    decade_pattern = "-".join(str(d) for d in sorted(decades, reverse=True))

    consec_count = sum(1 for j in range(5) if arr[j + 1] == arr[j] + 1)
    unique_endings = len({n % 10 for n in arr})

    col_counts = {}
    for n in arr:
        c = (n - 1) % 5 + 1
        col_counts[c] = col_counts.get(c, 0) + 1
    col_pattern = "-".join(str(v) for v in sorted(col_counts.values()))

    unique_rows = len({(n - 1) // 5 + 1 for n in arr})

    gaps_arr = [arr[j + 1] - arr[j] for j in range(5)]
    mean_gap = sum(gaps_arr) / 5.0
    max_gap_val = max(gaps_arr)

    neighbor_pairs = count_neighbor_pairs(arr)

    # Individual scores with weights
    score_sum = _make_score(eval_sum(arr), RULE_WEIGHTS["sum"])
    score_parity = _make_score(eval_parity(arr), RULE_WEIGHTS["parity"])
    pts_decades, _ = eval_decades(arr)
    score_decades = _make_score(pts_decades, RULE_WEIGHTS["decades"])
    score_consec = _make_score(eval_consecutiveness(arr), RULE_WEIGHTS["consecutiveness"])
    score_endings = _make_score(eval_endings(arr), RULE_WEIGHTS["endings"])
    pts_columns, _ = eval_columns(arr)
    score_columns = _make_score(pts_columns, RULE_WEIGHTS["columns"])
    score_rows = _make_score(eval_rows(arr), RULE_WEIGHTS["rows"])
    pts_gaps, _, _ = eval_gaps(arr)
    score_gaps = _make_score(pts_gaps, RULE_WEIGHTS["gaps"])
    score_neighbors = _make_score(eval_neighbors(arr), RULE_WEIGHTS["neighbors"])

    total_score = (
        score_sum.weighted + score_parity.weighted + score_decades.weighted
        + score_consec.weighted + score_endings.weighted + score_columns.weighted
        + score_rows.weighted + score_gaps.weighted + score_neighbors.weighted
    )

    return EuroDreamsStats(
        sum=total,
        evens=evens,
        odds=6 - evens,
        decade_pattern=decade_pattern,
        consec_count=consec_count,
        unique_endings=unique_endings,
        col_pattern=col_pattern,
        unique_rows=unique_rows,
        mean_gap=round(mean_gap, 1),
        max_gap=max_gap_val,
        neighbor_pairs=neighbor_pairs,
        scores={
            "sum": score_sum,
            "parity": score_parity,
            "decades": score_decades,
            "consecutiveness": score_consec,
            "endings": score_endings,
            "columns": score_columns,
            "rows": score_rows,
            "gaps": score_gaps,
            "neighbors": score_neighbors,
        },
        total_score=total_score,
    )


@dataclass
class HistoricalInput:
    """Historical data for weighted generation."""
    frequencies: Optional[Dict[int, int]] = None
    dream_frequencies: Optional[Dict[int, int]] = None
    total_draws: Optional[int] = None


def generate_frankenstein(
    max_iterations: int = 50_000,
    historical: Optional[HistoricalInput] = None,
) -> List[int]:
    """Generate a 6-number combination in the realistic zone [25-35].

    Uses adaptive weights if historical data is provided.

    Args:
        max_iterations: Maximum attempts before returning best found.
        historical: Optional historical data for weighted generation.

    Returns:
        List of 6 sorted numbers (1-40) in the realistic score zone.
    """
    TARGET_MIN = 25
    TARGET_MAX = 35

    # Pre-calculate weight table if historical data available
    weights = None
    if historical and historical.frequencies and historical.total_draws:
        weights = calculate_number_weights(
            historical.frequencies, historical.total_draws
        )

    best_combo: Optional[List[int]] = None
    best_distance = float("inf")

    for _ in range(max_iterations):
        nums: set[int] = set()
        if weights:
            # Weighted generation: cold numbers have more probability
            while len(nums) < 6:
                nums.add(weighted_random_number(weights))
        else:
            # Uniform generation (fallback without historical data)
            while len(nums) < 6:
                nums.add(random.randint(1, 40))

        arr = sorted(nums)
        score = score_combo(arr)

        # If in target range [25-35], accept immediately
        if TARGET_MIN <= score <= TARGET_MAX:
            return arr

        # Fallback: keep closest to center of range (30)
        distance = abs(score - 30)
        if distance < best_distance:
            best_distance = distance
            best_combo = arr

    return best_combo or []


def generate_dream(historical: Optional[HistoricalInput] = None) -> int:
    """Generate a dream number (1-5).

    Uses historical frequencies as weights if available,
    otherwise uses a calibrated default distribution.

    Args:
        historical: Optional historical data with dream frequencies.

    Returns:
        A dream number between 1 and 5.
    """
    if historical and historical.dream_frequencies:
        # Dynamic weights based on actual historical frequency
        dream_weights = [
            (d, historical.dream_frequencies.get(d, 1))
            for d in range(1, 6)
        ]
    else:
        # Static calibrated fallback
        dream_weights = [
            (1, 23), (2, 17), (3, 22), (4, 19), (5, 19),
        ]

    total_weight = sum(w for _, w in dream_weights)
    rand = random.random() * total_weight

    for dream, weight in dream_weights:
        rand -= weight
        if rand <= 0:
            return dream

    return 1  # Fallback
