from sqlalchemy import Column, Integer, String, Float, Boolean, Date, UniqueConstraint, ForeignKey
from app.database import Base


class ScoreRecord(Base):
    __tablename__ = "score_records"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), ForeignKey("stocks.ticker"), nullable=False, index=True)
    score_date = Column(Date, nullable=False)

    total_score = Column(Float)
    value_score = Column(Float)
    growth_score = Column(Float)
    quality_score = Column(Float)
    momentum_score = Column(Float)

    rank = Column(Integer)
    in_top20 = Column(Boolean, default=False)

    __table_args__ = (UniqueConstraint("ticker", "score_date", name="uq_score_ticker_date"),)
