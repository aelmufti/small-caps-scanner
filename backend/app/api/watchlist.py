from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud import watchlist as crud_wl, stocks as crud_stocks, scores as crud_scores
from app.schemas.watchlist import WatchlistEntryCreate, WatchlistEntryUpdate, WatchlistEntryRead

router = APIRouter()


@router.get("", response_model=list[WatchlistEntryRead])
def get_watchlist(db: Session = Depends(get_db)):
    entries = crud_wl.get_all(db)
    result = []
    for entry in entries:
        stock = crud_stocks.get_stock(db, entry.ticker)
        snapshot = crud_stocks.get_latest_snapshot(db, entry.ticker)
        score = crud_scores.get_latest_score(db, entry.ticker)
        item = WatchlistEntryRead.model_validate(entry)
        if stock:
            item.name = stock.name
            item.sector = stock.sector
        if snapshot:
            item.price = snapshot.price
        if score:
            item.total_score = score.total_score
        result.append(item)
    return result


@router.post("", response_model=WatchlistEntryRead, status_code=201)
def add_to_watchlist(body: WatchlistEntryCreate, db: Session = Depends(get_db)):
    existing = crud_wl.get_by_ticker(db, body.ticker.upper())
    if existing:
        raise HTTPException(status_code=409, detail=f"{body.ticker} already in watchlist")
    # Ensure stock exists in DB (at minimum create a placeholder)
    stock = crud_stocks.get_stock(db, body.ticker.upper())
    if not stock:
        crud_stocks.upsert_stock(db, body.ticker.upper(), {"is_active": True})
    entry = crud_wl.add(
        db,
        ticker=body.ticker.upper(),
        price_alert_above=body.price_alert_above,
        price_alert_below=body.price_alert_below,
        notes=body.notes,
    )
    return WatchlistEntryRead.model_validate(entry)


@router.patch("/{ticker}", response_model=WatchlistEntryRead)
def update_watchlist_entry(ticker: str, body: WatchlistEntryUpdate, db: Session = Depends(get_db)):
    entry = crud_wl.update(
        db,
        ticker.upper(),
        price_alert_above=body.price_alert_above,
        price_alert_below=body.price_alert_below,
        notes=body.notes,
    )
    if not entry:
        raise HTTPException(status_code=404, detail=f"{ticker} not in watchlist")
    return WatchlistEntryRead.model_validate(entry)


@router.delete("/{ticker}", status_code=204)
def remove_from_watchlist(ticker: str, db: Session = Depends(get_db)):
    removed = crud_wl.remove(db, ticker.upper())
    if not removed:
        raise HTTPException(status_code=404, detail=f"{ticker} not in watchlist")
