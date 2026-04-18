from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from app.models.watchlist import WatchlistEntry


def get_all(db: Session) -> list[WatchlistEntry]:
    return db.query(WatchlistEntry).order_by(WatchlistEntry.added_at.desc()).all()


def get_by_ticker(db: Session, ticker: str) -> Optional[WatchlistEntry]:
    return db.query(WatchlistEntry).filter(WatchlistEntry.ticker == ticker).first()


def add(db: Session, ticker: str, price_alert_above: Optional[float] = None,
        price_alert_below: Optional[float] = None, notes: Optional[str] = None) -> WatchlistEntry:
    entry = WatchlistEntry(
        ticker=ticker,
        added_at=datetime.utcnow(),
        price_alert_above=price_alert_above,
        price_alert_below=price_alert_below,
        notes=notes,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def update(db: Session, ticker: str, **kwargs) -> Optional[WatchlistEntry]:
    entry = get_by_ticker(db, ticker)
    if not entry:
        return None
    for key, value in kwargs.items():
        if hasattr(entry, key):
            setattr(entry, key, value)
    db.commit()
    db.refresh(entry)
    return entry


def remove(db: Session, ticker: str) -> bool:
    entry = get_by_ticker(db, ticker)
    if not entry:
        return False
    db.delete(entry)
    db.commit()
    return True
