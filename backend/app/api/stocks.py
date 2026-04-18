from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.crud import stocks as crud_stocks, scores as crud_scores
from app.schemas.stock import StockRead, StockDetail, SnapshotRead
from app.schemas.score import ScoreRecordRead
from app.models.stock import Stock, DailySnapshot
from app.models.score import ScoreRecord

router = APIRouter()


@router.get("", response_model=list[StockDetail])
def list_stocks(
    pea_pme_only: bool = False,
    sector: Optional[str] = None,
    market: Optional[str] = None,
    min_market_cap: Optional[float] = None,
    max_market_cap: Optional[float] = None,
    min_score: Optional[float] = None,
    max_score: Optional[float] = None,
    sort_by: str = "total_score",
    order: str = "desc",
    limit: int = 200,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    # Get latest snapshot date and score date in one query each
    latest_snap_date = db.query(func.max(DailySnapshot.snapshot_date)).scalar()
    latest_score_date = db.query(func.max(ScoreRecord.score_date)).scalar()

    # Batch fetch all snapshots and scores for the latest date
    snap_map: dict[str, DailySnapshot] = {}
    if latest_snap_date:
        snaps = db.query(DailySnapshot).filter(DailySnapshot.snapshot_date == latest_snap_date).all()
        snap_map = {s.ticker: s for s in snaps}

    score_map: dict[str, ScoreRecord] = {}
    if latest_score_date:
        scores = db.query(ScoreRecord).filter(ScoreRecord.score_date == latest_score_date).all()
        score_map = {s.ticker: s for s in scores}

    # Fetch filtered stocks
    stocks = crud_stocks.get_all_stocks(
        db,
        pea_pme_only=pea_pme_only,
        sector=sector,
        market=market,
        min_market_cap=min_market_cap,
        max_market_cap=max_market_cap,
    )

    results: list[StockDetail] = []
    for stock in stocks:
        score_record = score_map.get(stock.ticker)
        total_score = score_record.total_score if score_record else None

        if min_score is not None and (total_score is None or total_score < min_score):
            continue
        if max_score is not None and (total_score is not None and total_score > max_score):
            continue

        detail = StockDetail.model_validate(stock)
        snapshot = snap_map.get(stock.ticker)
        if snapshot:
            detail.latest_snapshot = SnapshotRead.model_validate(snapshot)
        if score_record:
            detail.latest_score = score_record.total_score
            detail.latest_rank = score_record.rank
        results.append(detail)

    # Sort
    reverse = order == "desc"
    if sort_by == "total_score":
        results.sort(key=lambda x: x.latest_score if x.latest_score is not None else -1, reverse=reverse)
    elif sort_by == "market_cap":
        results.sort(key=lambda x: x.market_cap or 0, reverse=reverse)
    elif sort_by == "name":
        results.sort(key=lambda x: x.name or "", reverse=reverse)

    return results[offset: offset + limit]


@router.get("/{ticker}", response_model=StockDetail)
def get_stock(ticker: str, db: Session = Depends(get_db)):
    stock = crud_stocks.get_stock(db, ticker.upper())
    if not stock:
        raise HTTPException(status_code=404, detail=f"Stock {ticker} not found")

    snapshot = crud_stocks.get_latest_snapshot(db, ticker.upper())
    score_record = crud_scores.get_latest_score(db, ticker.upper())

    detail = StockDetail.model_validate(stock)
    if snapshot:
        detail.latest_snapshot = SnapshotRead.model_validate(snapshot)
    if score_record:
        detail.latest_score = score_record.total_score
        detail.latest_rank = score_record.rank
    return detail


@router.get("/{ticker}/history")
def get_stock_history(ticker: str, limit: int = 90, db: Session = Depends(get_db)):
    stock = crud_stocks.get_stock(db, ticker.upper())
    if not stock:
        raise HTTPException(status_code=404, detail=f"Stock {ticker} not found")

    snapshots = crud_stocks.get_snapshots_for_ticker(db, ticker.upper(), limit=limit)
    scores = crud_scores.get_score_history(db, ticker.upper(), limit=limit)

    return {
        "ticker": ticker.upper(),
        "snapshots": [SnapshotRead.model_validate(s) for s in snapshots],
        "scores": [ScoreRecordRead.model_validate(s) for s in scores],
    }
