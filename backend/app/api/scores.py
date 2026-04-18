from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud import scores as crud_scores, stocks as crud_stocks
from app.schemas.score import LeaderboardItem, ScoreRecordRead

router = APIRouter()


@router.get("/leaderboard", response_model=list[LeaderboardItem])
def get_leaderboard(
    limit: int = 20,
    score_date: Optional[date] = None,
    db: Session = Depends(get_db),
):
    records = crud_scores.get_leaderboard(db, limit=limit, score_date=score_date)
    items: list[LeaderboardItem] = []
    for rec in records:
        stock = crud_stocks.get_stock(db, rec.ticker)
        snapshot = crud_stocks.get_latest_snapshot(db, rec.ticker)
        items.append(LeaderboardItem(
            rank=rec.rank,
            ticker=rec.ticker,
            name=stock.name if stock else None,
            sector=stock.sector if stock else None,
            market=stock.market if stock else None,
            market_cap=stock.market_cap if stock else None,
            pea_pme_eligible=stock.pea_pme_eligible if stock else False,
            total_score=rec.total_score,
            value_score=rec.value_score,
            growth_score=rec.growth_score,
            quality_score=rec.quality_score,
            momentum_score=rec.momentum_score,
            price=snapshot.price if snapshot else None,
            pe_ratio=snapshot.pe_ratio if snapshot else None,
            revenue_growth_yoy=snapshot.revenue_growth_yoy if snapshot else None,
            roe=snapshot.roe if snapshot else None,
            score_date=rec.score_date,
        ))
    return items


@router.get("/history/{ticker}", response_model=list[ScoreRecordRead])
def get_score_history(ticker: str, limit: int = 90, db: Session = Depends(get_db)):
    return crud_scores.get_score_history(db, ticker.upper(), limit=limit)


@router.get("/{ticker}", response_model=ScoreRecordRead)
def get_latest_score(ticker: str, db: Session = Depends(get_db)):
    record = crud_scores.get_latest_score(db, ticker.upper())
    if not record:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"No score for {ticker}")
    return record
