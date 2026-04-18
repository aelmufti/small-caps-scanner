from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel


class StockBase(BaseModel):
    ticker: str
    name: Optional[str] = None
    isin: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None
    market: Optional[str] = None
    currency: str = "EUR"
    market_cap: Optional[float] = None
    employees: Optional[int] = None
    pea_pme_eligible: bool = False
    is_active: bool = True


class StockCreate(StockBase):
    pass


class StockRead(StockBase):
    id: int
    last_updated: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SnapshotRead(BaseModel):
    ticker: str
    snapshot_date: date
    price: Optional[float] = None
    price_3m_ago: Optional[float] = None
    price_6m_ago: Optional[float] = None
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    ev_ebitda: Optional[float] = None
    price_to_fcf: Optional[float] = None
    revenue_growth_yoy: Optional[float] = None
    eps_growth_yoy: Optional[float] = None
    fcf_growth_yoy: Optional[float] = None
    roe: Optional[float] = None
    roic: Optional[float] = None
    debt_to_equity: Optional[float] = None
    interest_coverage: Optional[float] = None
    gross_margin: Optional[float] = None
    volume_avg_30d: Optional[float] = None

    class Config:
        from_attributes = True


class StockDetail(StockRead):
    latest_snapshot: Optional[SnapshotRead] = None
    latest_score: Optional[float] = None
    latest_rank: Optional[int] = None
    price_change_1d_pct: Optional[float] = None
