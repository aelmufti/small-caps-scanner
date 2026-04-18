"""Value sub-scorer: P/E, P/B, EV/EBITDA, P/FCF."""

from typing import Optional
from app.scoring.normalizer import linear_score, weighted_average

# P/E breakpoints: lower is better
PE_BREAKPOINTS = [
    (0, 100), (8, 100), (12, 85), (18, 60), (25, 35), (35, 0)
]

# P/B breakpoints: lower is better
PB_BREAKPOINTS = [
    (0, 100), (0.8, 100), (1.5, 80), (3.0, 50), (5.0, 0)
]

# EV/EBITDA breakpoints: lower is better
EV_EBITDA_BREAKPOINTS = [
    (0, 100), (5, 100), (8, 80), (12, 55), (18, 25), (25, 0)
]

# P/FCF breakpoints: lower is better
PFCF_BREAKPOINTS = [
    (0, 100), (10, 100), (15, 80), (25, 50), (40, 20), (60, 0)
]

WEIGHTS = {
    "pe": 0.30,
    "pb": 0.25,
    "ev_ebitda": 0.25,
    "pfcf": 0.20,
}


def score_value(
    pe_ratio: Optional[float],
    pb_ratio: Optional[float],
    ev_ebitda: Optional[float],
    price_to_fcf: Optional[float],
) -> Optional[float]:
    """Return value sub-score 0-100, or None if all inputs are None."""
    scores: dict[str, Optional[float]] = {}

    if pe_ratio is not None and pe_ratio > 0:
        scores["pe"] = linear_score(pe_ratio, PE_BREAKPOINTS)
    else:
        scores["pe"] = None

    if pb_ratio is not None and pb_ratio > 0:
        scores["pb"] = linear_score(pb_ratio, PB_BREAKPOINTS)
    else:
        scores["pb"] = None

    if ev_ebitda is not None and ev_ebitda > 0:
        scores["ev_ebitda"] = linear_score(ev_ebitda, EV_EBITDA_BREAKPOINTS)
    else:
        scores["ev_ebitda"] = None

    if price_to_fcf is not None and price_to_fcf > 0:
        scores["pfcf"] = linear_score(price_to_fcf, PFCF_BREAKPOINTS)
    else:
        scores["pfcf"] = None

    return weighted_average(scores, WEIGHTS)
