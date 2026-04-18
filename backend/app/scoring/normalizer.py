"""
Normalization utilities for the scoring engine.
All scoring functions use piecewise linear interpolation between breakpoints.
"""

from typing import Optional


def linear_score(value: float, breakpoints: list[tuple[float, float]]) -> float:
    """
    Piecewise linear interpolation between (threshold, score) breakpoints.

    breakpoints: list of (threshold, score) pairs, sorted by threshold ascending.
    - If value <= first threshold: returns first score
    - If value >= last threshold: returns last score
    - Otherwise: linearly interpolates between the two surrounding breakpoints

    Example:
        linear_score(10, [(5, 100), (15, 70), (25, 40), (35, 0)])
        → 85.0  (halfway between 100 and 70)
    """
    if not breakpoints:
        return 50.0

    thresholds = [bp[0] for bp in breakpoints]
    scores = [bp[1] for bp in breakpoints]

    if value <= thresholds[0]:
        return float(scores[0])
    if value >= thresholds[-1]:
        return float(scores[-1])

    for i in range(len(thresholds) - 1):
        if thresholds[i] <= value <= thresholds[i + 1]:
            t_lo, t_hi = thresholds[i], thresholds[i + 1]
            s_lo, s_hi = scores[i], scores[i + 1]
            if t_hi == t_lo:
                return float(s_lo)
            ratio = (value - t_lo) / (t_hi - t_lo)
            return float(s_lo + ratio * (s_hi - s_lo))

    return float(scores[-1])


def clamp(value: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, value))


def weighted_average(
    scores: dict[str, Optional[float]],
    weights: dict[str, float],
) -> Optional[float]:
    """
    Compute weighted average, ignoring None values and renormalizing weights.
    Returns None if all scores are None.
    """
    total_weight = 0.0
    total_score = 0.0

    for key, weight in weights.items():
        score = scores.get(key)
        if score is not None:
            total_score += score * weight
            total_weight += weight

    if total_weight == 0:
        return None

    return clamp(total_score / total_weight)
