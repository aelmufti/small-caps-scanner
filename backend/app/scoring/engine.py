"""
Scoring engine: orchestrates all sub-scorers and produces ranked ScoreResult objects.
"""

import logging
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from app.scoring.value import score_value
from app.scoring.growth import score_growth
from app.scoring.quality import score_quality
from app.scoring.momentum import score_momentum
from app.scoring.normalizer import weighted_average
from app.fetchers.yfinance_client import FundamentalsData

logger = logging.getLogger(__name__)

SCORE_WEIGHTS = {
    "value": 0.25,
    "growth": 0.25,
    "quality": 0.30,
    "momentum": 0.20,
}


@dataclass
class ScoreResult:
    ticker: str
    score_date: date
    total_score: Optional[float]
    value_score: Optional[float]
    growth_score: Optional[float]
    quality_score: Optional[float]
    momentum_score: Optional[float]
    rank: int = 0
    in_top20: bool = False
    sub_scores: dict = field(default_factory=dict)


class ScoringEngine:
    def __init__(self, market_return_6m: Optional[float] = None):
        """
        market_return_6m: CAC Small 6-month return (decimal) for relative momentum.
        Fetched once per scan cycle.
        """
        self.market_return_6m = market_return_6m

    def score_stock(self, data: FundamentalsData) -> ScoreResult:
        """Score a single stock from its FundamentalsData."""
        v = score_value(
            pe_ratio=data.pe_ratio,
            pb_ratio=data.pb_ratio,
            ev_ebitda=data.ev_ebitda,
            price_to_fcf=data.price_to_fcf,
        )

        g = score_growth(
            revenue_growth_yoy=data.revenue_growth_yoy,
            eps_growth_yoy=data.eps_growth_yoy,
            fcf_growth_yoy=data.fcf_growth_yoy,
        )

        q = score_quality(
            roe=data.roe,
            roic=data.roic,
            debt_to_equity=data.debt_to_equity,
            interest_coverage=data.interest_coverage,
            gross_margin=data.gross_margin,
        )

        m = score_momentum(
            price=data.price,
            price_3m_ago=data.price_3m_ago,
            price_6m_ago=data.price_6m_ago,
            market_return_6m=self.market_return_6m,
        )

        # Require at least 2 of 4 sub-scores to have data
        available = sum(x is not None for x in [v, g, q, m])
        if available < 2:
            return ScoreResult(
                ticker=data.ticker,
                score_date=date.today(),
                total_score=None,
                value_score=v,
                growth_score=g,
                quality_score=q,
                momentum_score=m,
            )

        total = weighted_average(
            {"value": v, "growth": g, "quality": q, "momentum": m},
            SCORE_WEIGHTS,
        )

        # Penalize missing sub-scores: -5 per missing dimension
        missing = 4 - available
        if total is not None:
            total = max(0.0, total - missing * 5)

        logger.debug(
            f"{data.ticker}: total={total:.1f} "
            f"V={v} G={g} Q={q} M={m}"
        )

        return ScoreResult(
            ticker=data.ticker,
            score_date=date.today(),
            total_score=total,
            value_score=v,
            growth_score=g,
            quality_score=q,
            momentum_score=m,
        )

    def score_all(self, all_data: list[FundamentalsData]) -> list[ScoreResult]:
        """
        Score all stocks and assign ranks (1 = best).
        Stocks with no score (total_score=None) are ranked last.
        """
        results: list[ScoreResult] = []
        for data in all_data:
            try:
                # Skip micro-caps under €5M — data too unreliable
                if data.market_cap is not None and data.market_cap < 5_000_000:
                    logger.debug(f"Skip {data.ticker}: market cap {data.market_cap:.0f} < 5M€")
                    continue
                result = self.score_stock(data)
                results.append(result)
            except Exception as e:
                logger.error(f"Scoring failed for {data.ticker}: {e}")

        # Sort: scored stocks first (desc by total_score), unscored last
        scored = sorted(
            [r for r in results if r.total_score is not None],
            key=lambda r: r.total_score,
            reverse=True,
        )
        unscored = [r for r in results if r.total_score is None]

        for rank, result in enumerate(scored, start=1):
            result.rank = rank
            result.in_top20 = rank <= 20

        for rank, result in enumerate(unscored, start=len(scored) + 1):
            result.rank = rank
            result.in_top20 = False

        all_results = scored + unscored
        logger.info(f"Scored {len(scored)} stocks, {len(unscored)} unscored")
        return all_results
