from datetime import date
from typing import Optional
from sqlalchemy.orm import Session
from app.models.score import ScoreRecord
from app.scoring.engine import ScoreResult


def upsert_score(db: Session, result: ScoreResult) -> ScoreRecord:
    record = (
        db.query(ScoreRecord)
        .filter(ScoreRecord.ticker == result.ticker, ScoreRecord.score_date == result.score_date)
        .first()
    )
    if record is None:
        record = ScoreRecord(ticker=result.ticker, score_date=result.score_date)
        db.add(record)
    record.total_score = result.total_score
    record.value_score = result.value_score
    record.growth_score = result.growth_score
    record.quality_score = result.quality_score
    record.momentum_score = result.momentum_score
    record.rank = result.rank
    record.in_top20 = result.in_top20
    db.commit()
    db.refresh(record)
    return record


def get_latest_score(db: Session, ticker: str) -> Optional[ScoreRecord]:
    return (
        db.query(ScoreRecord)
        .filter(ScoreRecord.ticker == ticker)
        .order_by(ScoreRecord.score_date.desc())
        .first()
    )


def get_leaderboard(db: Session, limit: int = 20, score_date: Optional[date] = None) -> list[ScoreRecord]:
    q = db.query(ScoreRecord)
    if score_date:
        q = q.filter(ScoreRecord.score_date == score_date)
    else:
        # Get the latest available date
        latest = db.query(ScoreRecord.score_date).order_by(ScoreRecord.score_date.desc()).first()
        if latest:
            q = q.filter(ScoreRecord.score_date == latest[0])
    return (
        q.filter(ScoreRecord.total_score.isnot(None))
        .order_by(ScoreRecord.total_score.desc())
        .limit(limit)
        .all()
    )


def get_score_history(db: Session, ticker: str, limit: int = 90) -> list[ScoreRecord]:
    return (
        db.query(ScoreRecord)
        .filter(ScoreRecord.ticker == ticker)
        .order_by(ScoreRecord.score_date.desc())
        .limit(limit)
        .all()
    )


def get_previous_day_scores(db: Session, reference_date: date) -> dict[str, ScoreRecord]:
    """Get the most recent scores before reference_date for change detection."""
    from sqlalchemy import func
    subq = (
        db.query(
            ScoreRecord.ticker,
            func.max(ScoreRecord.score_date).label("max_date"),
        )
        .filter(ScoreRecord.score_date < reference_date)
        .group_by(ScoreRecord.ticker)
        .subquery()
    )
    records = (
        db.query(ScoreRecord)
        .join(subq, (ScoreRecord.ticker == subq.c.ticker) & (ScoreRecord.score_date == subq.c.max_date))
        .all()
    )
    return {r.ticker: r for r in records}
