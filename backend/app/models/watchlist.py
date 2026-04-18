from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, UniqueConstraint
from app.database import Base


class WatchlistEntry(Base):
    __tablename__ = "watchlist"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), ForeignKey("stocks.ticker"), nullable=False)
    added_at = Column(DateTime, default=datetime.utcnow)
    price_alert_above = Column(Float, nullable=True)
    price_alert_below = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)

    __table_args__ = (UniqueConstraint("ticker", name="uq_watchlist_ticker"),)
