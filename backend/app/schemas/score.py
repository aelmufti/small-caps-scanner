from datetime import date
from typing import Optional
from pydantic import BaseModel


class ScoreRecordRead(BaseModel):
    ticker: str
    score_date: date
    total_score: Optional[float] = None
    value_score: Optional[float] = None
    growth_score: Optional[float] = None
    quality_score: Optional[float] = None
    momentum_score: Optional[float] = None
    rank: Optional[int] = None
    in_top20: bool = False

    class Config:
        from_attributes = True


class LeaderboardItem(BaseModel):
    rank: int
    ticker: str
    name: Optional[str] = None
    sector: Optional[str] = None
    market: Optional[str] = None
    market_cap: Optional[float] = None
    pea_pme_eligible: bool = False
    total_score: float
    value_score: Optional[float] = None
    growth_score: Optional[float] = None
    quality_score: Optional[float] = None
    momentum_score: Optional[float] = None
    price: Optional[float] = None
    pe_ratio: Optional[float] = None
    revenue_growth_yoy: Optional[float] = None
    roe: Optional[float] = None
    score_date: date
