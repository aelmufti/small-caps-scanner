"""Growth sub-scorer: Revenue growth, EPS growth, FCF growth."""

from typing import Optional
from app.scoring.normalizer import linear_score, weighted_average

# Revenue growth YoY breakpoints (as decimal: 0.20 = 20%)
REV_GROWTH_BREAKPOINTS = [
    (-0.20, 0), (-0.05, 10), (0.0, 30), (0.05, 50), (0.10, 70), (0.15, 85), (0.20, 100)
]

# EPS growth YoY breakpoints
EPS_GROWTH_BREAKPOINTS = [
    (-0.30, 0), (-0.10, 10), (0.0, 35), (0.05, 55), (0.15, 80), (0.25, 100)
]

# FCF growth YoY breakpoints
FCF_GROWTH_BREAKPOINTS = [
    (-0.30, 0), (-0.10, 10), (0.0, 50), (0.10, 75), (0.20, 100)
]

WEIGHTS = {
    "revenue": 0.40,
    "eps": 0.35,
    "fcf": 0.25,
}


def score_growth(
    revenue_growth_yoy: Optional[float],
    eps_growth_yoy: Optional[float],
    fcf_growth_yoy: Optional[float],
) -> Optional[float]:
    """Return growth sub-score 0-100, or None if all inputs are None."""
    scores: dict[str, Optional[float]] = {
        "revenue": linear_score(revenue_growth_yoy, REV_GROWTH_BREAKPOINTS) if revenue_growth_yoy is not None else None,
        "eps": linear_score(eps_growth_yoy, EPS_GROWTH_BREAKPOINTS) if eps_growth_yoy is not None else None,
        "fcf": linear_score(fcf_growth_yoy, FCF_GROWTH_BREAKPOINTS) if fcf_growth_yoy is not None else None,
    }
    return weighted_average(scores, WEIGHTS)
