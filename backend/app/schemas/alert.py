from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class AlertCreate(BaseModel):
    ticker: Optional[str] = None
    alert_type: str  # top20_entry | score_change | price_target | daily_summary
    threshold: Optional[float] = None
    direction: Optional[str] = None  # above | below


class AlertRead(BaseModel):
    id: int
    ticker: Optional[str] = None
    alert_type: str
    threshold: Optional[float] = None
    direction: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AlertHistoryRead(BaseModel):
    id: int
    alert_id: Optional[int] = None
    ticker: Optional[str] = None
    alert_type: str
    triggered_at: datetime
    message: Optional[str] = None
    sent_telegram: bool
    sent_websocket: bool

    class Config:
        from_attributes = True
