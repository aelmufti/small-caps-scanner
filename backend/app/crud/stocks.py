from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from app.models.stock import Stock, DailySnapshot
from app.schemas.stock import StockCreate


def get_stock(db: Session, ticker: str) -> Optional[Stock]:
    return db.query(Stock).filter(Stock.ticker == ticker).first()


def get_all_stocks(
    db: Session,
    pea_pme_only: bool = False,
    is_active: bool = True,
    sector: Optional[str] = None,
    market: Optional[str] = None,
    min_market_cap: Optional[float] = None,
    max_market_cap: Optional[float] = None,
) -> list[Stock]:
    q = db.query(Stock)
    if is_active:
        q = q.filter(Stock.is_active == True)
    if pea_pme_only:
        q = q.filter(Stock.pea_pme_eligible == True)
    if sector:
        q = q.filter(Stock.sector == sector)
    if market:
        q = q.filter(Stock.market == market)
    if min_market_cap is not None:
        q = q.filter(Stock.market_cap >= min_market_cap)
    if max_market_cap is not None:
        q = q.filter(Stock.market_cap <= max_market_cap)
    return q.all()


def upsert_stock(db: Session, ticker: str, data: dict) -> Stock:
    stock = db.query(Stock).filter(Stock.ticker == ticker).first()
    if stock is None:
        stock = Stock(ticker=ticker, created_at=datetime.utcnow())
        db.add(stock)
    for key, value in data.items():
        if hasattr(stock, key) and value is not None:
            setattr(stock, key, value)
    stock.last_updated = datetime.utcnow()
    db.commit()
    db.refresh(stock)
    return stock


def upsert_snapshot(db: Session, ticker: str, snapshot_date, data: dict) -> DailySnapshot:
    snap = (
        db.query(DailySnapshot)
        .filter(DailySnapshot.ticker == ticker, DailySnapshot.snapshot_date == snapshot_date)
        .first()
    )
    if snap is None:
        snap = DailySnapshot(ticker=ticker, snapshot_date=snapshot_date)
        db.add(snap)
    for key, value in data.items():
        if hasattr(snap, key):
            setattr(snap, key, value)
    db.commit()
    db.refresh(snap)
    return snap


def get_latest_snapshot(db: Session, ticker: str) -> Optional[DailySnapshot]:
    return (
        db.query(DailySnapshot)
        .filter(DailySnapshot.ticker == ticker)
        .order_by(DailySnapshot.snapshot_date.desc())
        .first()
    )


def get_snapshots_for_ticker(db: Session, ticker: str, limit: int = 90) -> list[DailySnapshot]:
    return (
        db.query(DailySnapshot)
        .filter(DailySnapshot.ticker == ticker)
        .order_by(DailySnapshot.snapshot_date.desc())
        .limit(limit)
        .all()
    )
