"""Quality sub-scorer: ROE, ROIC, Debt/Equity, Interest Coverage, Gross Margin."""

from typing import Optional
from app.scoring.normalizer import linear_score, weighted_average

# ROE breakpoints (as decimal: 0.20 = 20%)
ROE_BREAKPOINTS = [
    (-0.10, 0), (0.0, 10), (0.05, 35), (0.10, 60), (0.15, 80), (0.20, 100)
]

# ROIC breakpoints
ROIC_BREAKPOINTS = [
    (-0.05, 0), (0.0, 5), (0.03, 25), (0.07, 50), (0.10, 75), (0.15, 100)
]

# Debt/Equity breakpoints: lower is better
DE_BREAKPOINTS = [
    (0.0, 100), (0.2, 100), (0.5, 80), (1.0, 55), (2.0, 25), (3.0, 5), (5.0, 0)
]

# Interest coverage breakpoints: higher is better
IC_BREAKPOINTS = [
    (0.0, 0), (1.0, 5), (2.0, 25), (4.0, 55), (7.0, 80), (10.0, 100)
]

# Gross margin breakpoints (as decimal: 0.60 = 60%)
GM_BREAKPOINTS = [
    (0.0, 0), (0.05, 5), (0.15, 25), (0.25, 50), (0.40, 75), (0.60, 100)
]

WEIGHTS = {
    "roe": 0.25,
    "roic": 0.25,
    "de": 0.20,
    "ic": 0.15,
    "gm": 0.15,
}


def score_quality(
    roe: Optional[float],
    roic: Optional[float],
    debt_to_equity: Optional[float],
    interest_coverage: Optional[float],
    gross_margin: Optional[float],
) -> Optional[float]:
    """Return quality sub-score 0-100, or None if all inputs are None."""
    scores: dict[str, Optional[float]] = {
        "roe": linear_score(roe, ROE_BREAKPOINTS) if roe is not None else None,
        "roic": linear_score(roic, ROIC_BREAKPOINTS) if roic is not None else None,
        "de": linear_score(debt_to_equity, DE_BREAKPOINTS) if debt_to_equity is not None else None,
        "ic": linear_score(interest_coverage, IC_BREAKPOINTS) if interest_coverage is not None else None,
        "gm": linear_score(gross_margin, GM_BREAKPOINTS) if gross_margin is not None else None,
    }
    return weighted_average(scores, WEIGHTS)
