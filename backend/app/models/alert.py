from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey
from app.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), nullable=True)  # NULL = global alert
    alert_type = Column(String(50), nullable=False)  # top20_entry | score_change | price_target | daily_summary
    threshold = Column(Float, nullable=True)
    direction = Column(String(10), nullable=True)  # above | below
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class AlertHistory(Base):
    __tablename__ = "alert_history"

    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(Integer, ForeignKey("alerts.id"), nullable=True)
    ticker = Column(String(20), nullable=True)
    alert_type = Column(String(50), nullable=False)
    triggered_at = Column(DateTime, default=datetime.utcnow)
    message = Column(Text)
    sent_telegram = Column(Boolean, default=False)
    sent_websocket = Column(Boolean, default=False)
