"""Frankenstein rule evaluation for EuroDreams combinations.

Implements the 9 statistical rules that score a 6-number combination.
Weights based on historical frequency of each rule's compliance.
"""

from dataclasses import dataclass, field
from typing import List

# Rule weights based on historical compliance frequency
# Essential (>90%): ×3 | Frequent (75-90%): ×2 | Variable (<75%): ×1
RULE_WEIGHTS: dict[str, int] = {
    "sum": 1,              # ~65% compliance     → Variable
    "parity": 2,           # ~80% compliance     → Frequent
    "decades": 3,          # ~91% compliance     → Essential
    "consecutiveness": 2,  # ~87% compliance     → Frequent
    "endings": 3,          # ~97% compliance     → Essential
    "columns": 2,          # ~76% compliance     → Frequent
    "rows": 3,             # ~94% compliance     → Essential
    "gaps": 3,             # ~90% compliance     → Essential
    "neighbors": 2,        # ~80% compliance     → Frequent
}

# Maximum weighted score: 2 × (4×3 + 4×2 + 1×1) = 42
MAX_WEIGHTED_SCORE = 2 * (
    RULE_WEIGHTS["sum"] + RULE_WEIGHTS["parity"] + RULE_WEIGHTS["decades"]
    + RULE_WEIGHTS["consecutiveness"] + RULE_WEIGHTS["endings"] + RULE_WEIGHTS["columns"]
    + RULE_WEIGHTS["rows"] + RULE_WEIGHTS["gaps"] + RULE_WEIGHTS["neighbors"]
)


@dataclass
class RuleScore:
    """Score for a single Frankenstein rule."""
    points: int       # 0, 1, or 2
    max_points: int = 2
    weight: int = 1   # Historical frequency multiplier
    weighted: int = 0
    weighted_max: int = 0

    def __post_init__(self):
        self.weighted = self.points * self.weight
        self.weighted_max = self.max_points * self.weight


# ─── Grid utilities (8 rows × 5 columns) ────────────────────────


def are_neighbors(a: int, b: int) -> bool:
    """Check if two numbers are physical neighbors on the 8×5 grid.

    Neighbors are adjacent horizontally, vertically, or diagonally.
    """
    row_a = (a - 1) // 5
    col_a = (a - 1) % 5
    row_b = (b - 1) // 5
    col_b = (b - 1) % 5
    dr = abs(row_a - row_b)
    dc = abs(col_a - col_b)
    return dr <= 1 and dc <= 1 and not (dr == 0 and dc == 0)


def count_neighbor_pairs(arr: List[int]) -> int:
    """Count physical neighbor pairs in a combination."""
    pairs = 0
    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            if are_neighbors(arr[i], arr[j]):
                pairs += 1
    return pairs


# ─── Individual rule evaluation functions ──────────────────────


def eval_sum(arr: List[int]) -> int:
    """Rule 1: Sum (×1) — Ideal [110-136] → 2pts | Acceptable [100-145] → 1pt."""
    total = sum(arr)
    if 110 <= total <= 136:
        return 2
    if 100 <= total <= 145:
        return 1
    return 0


def eval_parity(arr: List[int]) -> int:
    """Rule 2: Parity (×2) — Ideal 3 even/3 odd → 2pts | Acceptable 2/4 or 4/2 → 1pt."""
    evens = sum(1 for n in arr if n % 2 == 0)
    if evens == 3:
        return 2
    if evens in (2, 4):
        return 1
    return 0


def eval_decades(arr: List[int]) -> tuple[int, str]:
    """Rule 3: Decades (×3) — Ideal [2-2-1-1] → 2pts | Acceptable → 1pt.

    Returns (points, decade_pattern_string).
    """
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
    pattern = f"{decades[0]}-{decades[1]}-{decades[2]}-{decades[3]}"

    if pattern == "2-2-1-1":
        return 2, pattern
    if pattern in ("3-2-1-0", "3-1-1-1", "2-2-2-0"):
        return 1, pattern
    return 0, pattern


def eval_consecutiveness(arr: List[int]) -> int:
    """Rule 4: Consecutiveness (×2) — Ideal 0 consecutives → 2pts | Acceptable 1 → 1pt."""
    count = sum(1 for j in range(5) if arr[j + 1] == arr[j] + 1)
    if count == 0:
        return 2
    if count == 1:
        return 1
    return 0


def eval_endings(arr: List[int]) -> int:
    """Rule 5: Endings (×3) — Ideal 5 unique → 2pts | Acceptable 4 or 6 → 1pt."""
    unique = len({n % 10 for n in arr})
    if unique == 5:
        return 2
    if unique in (4, 6):
        return 1
    return 0


def eval_columns(arr: List[int]) -> tuple[int, str]:
    """Rule 6: Columns (×2) — Ideal [1-1-2-2] → 2pts | Acceptable → 1pt.

    Returns (points, column_pattern_string).
    """
    col_counts = [0] * 6  # Index 1-5
    for n in arr:
        c = (n - 1) % 5 + 1
        col_counts[c] += 1
    cols = [c for c in col_counts[1:] if c > 0]
    cols.sort()
    pattern = "-".join(str(c) for c in cols)
    clen = len(cols)

    if clen == 4 and cols == [1, 1, 2, 2]:
        return 2, pattern
    if (clen == 3 and cols == [1, 2, 3]) or (clen == 5 and cols == [1, 1, 1, 1, 2]):
        return 1, pattern
    return 0, pattern


def eval_rows(arr: List[int]) -> int:
    """Rule 7: Rows (×3) — Ideal 5 unique rows → 2pts | Acceptable 4 or 6 → 1pt."""
    unique = len({(n - 1) // 5 + 1 for n in arr})
    if unique == 5:
        return 2
    if unique in (4, 6):
        return 1
    return 0


def eval_gaps(arr: List[int]) -> tuple[int, float, int]:
    """Rule 8: Gaps (×3) — Ideal mean∈[5,10] & max≤15 → 2pts | Acceptable → 1pt.

    Returns (points, mean_gap, max_gap).
    """
    gaps = [arr[j + 1] - arr[j] for j in range(5)]
    mean_gap = sum(gaps) / 5.0
    max_gap = max(gaps)
    if 5 <= mean_gap <= 10 and max_gap <= 15:
        return 2, mean_gap, max_gap
    if 4 <= mean_gap <= 12 and max_gap <= 20:
        return 1, mean_gap, max_gap
    return 0, mean_gap, max_gap


def eval_neighbors(arr: List[int]) -> int:
    """Rule 9: Grid neighbors (×2) — Ideal ≤2 → 2pts | Acceptable 3 → 1pt."""
    pairs = count_neighbor_pairs(arr)
    if pairs <= 2:
        return 2
    if pairs == 3:
        return 1
    return 0
