"""Momentum sub-scorer: 3-month price change, 6-month price change, vs market."""

from typing import Optional
from app.scoring.normalizer import linear_score, weighted_average

# 3-month price change breakpoints (as decimal)
PERF_3M_BREAKPOINTS = [
    (-0.30, 0), (-0.20, 5), (-0.10, 15), (-0.05, 35), (0.0, 50),
    (0.05, 60), (0.10, 75), (0.20, 100)
]

# 6-month price change breakpoints
PERF_6M_BREAKPOINTS = [
    (-0.40, 0), (-0.25, 5), (-0.10, 25), (0.0, 45), (0.05, 55),
    (0.15, 75), (0.30, 100)
]

# Relative performance vs market (stock 6m - market 6m)
RELATIVE_BREAKPOINTS = [
    (-0.25, 0), (-0.15, 10), (-0.05, 30), (0.0, 50),
    (0.05, 70), (0.15, 100)
]

WEIGHTS = {
    "perf_3m": 0.40,
    "perf_6m": 0.35,
    "relative": 0.25,
}


def score_momentum(
    price: Optional[float],
    price_3m_ago: Optional[float],
    price_6m_ago: Optional[float],
    market_return_6m: Optional[float] = None,
) -> Optional[float]:
    """
    Return momentum sub-score 0-100, or None if all inputs are None.

    market_return_6m: CAC Small 6-month return (decimal), for relative calc.
    """
    scores: dict[str, Optional[float]] = {
        "perf_3m": None,
        "perf_6m": None,
        "relative": None,
    }

    if price and price_3m_ago and price_3m_ago > 0:
        perf_3m = (price - price_3m_ago) / price_3m_ago
        scores["perf_3m"] = linear_score(perf_3m, PERF_3M_BREAKPOINTS)

    if price and price_6m_ago and price_6m_ago > 0:
        perf_6m = (price - price_6m_ago) / price_6m_ago
        scores["perf_6m"] = linear_score(perf_6m, PERF_6M_BREAKPOINTS)

        if market_return_6m is not None:
            relative = perf_6m - market_return_6m
            scores["relative"] = linear_score(relative, RELATIVE_BREAKPOINTS)

    return weighted_average(scores, WEIGHTS)
