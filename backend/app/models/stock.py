from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Date, UniqueConstraint, ForeignKey
from app.database import Base


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(200))
    isin = Column(String(12))
    sector = Column(String(100))
    industry = Column(String(100))
    country = Column(String(50))
    market = Column(String(50))  # "Euronext Paris", "Euronext Growth", "Euronext Access"
    currency = Column(String(10), default="EUR")
    market_cap = Column(Float)
    employees = Column(Integer)
    pea_pme_eligible = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    last_updated = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class DailySnapshot(Base):
    __tablename__ = "daily_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), ForeignKey("stocks.ticker"), nullable=False, index=True)
    snapshot_date = Column(Date, nullable=False)

    # Price
    price = Column(Float)
    price_3m_ago = Column(Float)
    price_6m_ago = Column(Float)

    # Value metrics
    pe_ratio = Column(Float)
    pb_ratio = Column(Float)
    ev_ebitda = Column(Float)
    price_to_fcf = Column(Float)

    # Growth metrics
    revenue_growth_yoy = Column(Float)
    eps_growth_yoy = Column(Float)
    fcf_growth_yoy = Column(Float)

    # Quality metrics
    roe = Column(Float)
    roic = Column(Float)
    debt_to_equity = Column(Float)
    interest_coverage = Column(Float)
    gross_margin = Column(Float)

    # Other
    volume_avg_30d = Column(Float)

    __table_args__ = (UniqueConstraint("ticker", "snapshot_date", name="uq_snapshot_ticker_date"),)
