from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class WatchlistEntryCreate(BaseModel):
    ticker: str
    price_alert_above: Optional[float] = None
    price_alert_below: Optional[float] = None
    notes: Optional[str] = None


class WatchlistEntryUpdate(BaseModel):
    price_alert_above: Optional[float] = None
    price_alert_below: Optional[float] = None
    notes: Optional[str] = None


class WatchlistEntryRead(BaseModel):
    id: int
    ticker: str
    added_at: datetime
    price_alert_above: Optional[float] = None
    price_alert_below: Optional[float] = None
    notes: Optional[str] = None
    # Enriched fields from join
    name: Optional[str] = None
    price: Optional[float] = None
    total_score: Optional[float] = None
    sector: Optional[str] = None

    class Config:
        from_attributes = True
