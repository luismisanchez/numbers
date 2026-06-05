# Data Model: ML Frankenstein Post-Filter

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Key Function

```python
def _apply_frankenstein_filter(candidates: list[dict]) -> dict:
    """Select the best candidate using Frankenstein engine scores.

    Args:
        candidates: List of dicts from predict_combination, each with
                    'numbers' (list[int]) and 'confidence' (list[float]).

    Returns:
        The selected candidate dict, or the first candidate if all fail.
    """
```

## Algorithm

1. For each candidate, compute `score_combo(candidate["numbers"])` → total (0-42)
2. Filter candidates where 25 <= total <= 35 (zona ideal)
3. If filtered list is non-empty: select the one with highest total
4. If tie: select the one with highest mean(confidence)
5. If filtered list is empty: select the candidate with highest total among all 10
