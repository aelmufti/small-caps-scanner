"""
APScheduler jobs for the PEA-PME Scanner.
- Daily scan at 17:35 Paris time (after Euronext close at 17:30)
- Daily summary notification at 18:00 Paris time
"""

import asyncio
import logging
from datetime import date, datetime
from typing import Optional

import pytz
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.orm import Session

from app.config import get_settings

logger = logging.getLogger(__name__)
PARIS_TZ = pytz.timezone("Europe/Paris")


def run_daily_scan_sync(db: Session) -> dict:
    """
    Full scan pipeline: fetch → PEA-PME filter → score → persist → dispatch.
    This is synchronous (runs in background thread or called directly).
    Returns a summary dict.
    """
    from datetime import date as dt_date
    from app.fetchers.universe import get_universe
    from app.fetchers.yfinance_client import batch_fetch, get_market_reference_return, FundamentalsData, reset_session
    from app.fetchers.euronext_scraper import build_universe_from_euronext
    from app.filters.pea_pme import check_pea_pme_eligible
    from app.scoring.engine import ScoringEngine
    from app.crud import stocks as crud_stocks, scores as crud_scores
    from app.models.score import ScoreRecord

    today = dt_date.today()

    # Reset session before anything
    reset_session()

    # Build universe: Euronext live listings merged with seed list
    logger.info("Fetching Euronext listings...")
    euronext_listings = build_universe_from_euronext()
    euronext_data = {l.ticker: l for l in euronext_listings}

    # Merge seed list (ensures we never lose manually curated tickers)
    seed = get_universe()
    all_tickers: dict[str, None] = {l.ticker: None for l in euronext_listings}
    for s in seed:
        all_tickers.setdefault(s.ticker, None)
    tickers = list(all_tickers.keys())

    if euronext_listings:
        logger.info(f"Universe: {len(euronext_listings)} from Euronext + {len(seed)} seed = {len(tickers)} unique tickers")
    else:
        logger.warning(f"Euronext scrape failed — using seed only ({len(seed)} tickers)")

    logger.info(f"Starting daily scan for {len(tickers)} tickers...")

    # Fetch market reference for momentum
    market_return = get_market_reference_return(period_months=6)
    logger.info(f"CAC Small 6m return: {market_return}")

    # Fetch fundamentals from Yahoo Finance
    fundamentals = batch_fetch(tickers)

    # Process each ticker
    valid_data: list[FundamentalsData] = []
    for ticker, data in fundamentals.items():
        if data.error:
            # Only skip if we have no price data at all — otherwise persist partial data
            if data.price is None and data.price_3m_ago is None and data.price_6m_ago is None:
                logger.warning(f"Skip {ticker}: no data ({data.error})")
                continue
            logger.warning(f"Partial data for {ticker} (fundamentals failed): {data.error}")

        # Enrich with Euronext listing metadata
        euronext_info = euronext_data.get(ticker)

        country = data.country or (euronext_info.country if euronext_info else None) or "FR"
        sector = data.sector
        market = (euronext_info.market if euronext_info else None) or "Euronext Paris"

        # PEA-PME eligibility check
        eligibility = check_pea_pme_eligible(
            country=country,
            market_cap=data.market_cap,
            employees=data.employees,
            sector=sector,
            market=market,
        )

        # Upsert stock metadata
        stock_data = {
            "name": data.name or (euronext_info.name if euronext_info else None),
            "isin": data.isin or (euronext_info.isin if euronext_info else None),
            "sector": sector,
            "industry": data.industry,
            "country": country,
            "market": market,
            "currency": data.currency or "EUR",
            "market_cap": data.market_cap,
            "employees": data.employees,
            "pea_pme_eligible": eligibility.eligible,
            "is_active": True,
        }
        crud_stocks.upsert_stock(db, ticker, stock_data)

        # Upsert daily snapshot
        snapshot_data = {
            "price": data.price,
            "price_3m_ago": data.price_3m_ago,
            "price_6m_ago": data.price_6m_ago,
            "pe_ratio": data.pe_ratio,
            "pb_ratio": data.pb_ratio,
            "ev_ebitda": data.ev_ebitda,
            "price_to_fcf": data.price_to_fcf,
            "revenue_growth_yoy": data.revenue_growth_yoy,
            "eps_growth_yoy": data.eps_growth_yoy,
            "fcf_growth_yoy": data.fcf_growth_yoy,
            "roe": data.roe,
            "roic": data.roic,
            "debt_to_equity": data.debt_to_equity,
            "interest_coverage": data.interest_coverage,
            "gross_margin": data.gross_margin,
            "volume_avg_30d": data.volume_avg_30d,
        }
        crud_stocks.upsert_snapshot(db, ticker, today, snapshot_data)
        valid_data.append(data)

    # Score all stocks
    engine = ScoringEngine(market_return_6m=market_return)
    results = engine.score_all(valid_data)

    # Get previous scores for change detection
    old_scores_records = crud_scores.get_previous_day_scores(db, today)

    # Persist new scores
    for result in results:
        crud_scores.upsert_score(db, result)

    # Async notifications (run in event loop if available)
    try:
        from app.notifications.dispatcher import check_and_dispatch
        from app.scoring.engine import ScoreResult

        old_scores_map = {}
        for ticker, record in old_scores_records.items():
            old_scores_map[ticker] = ScoreResult(
                ticker=record.ticker,
                score_date=record.score_date,
                total_score=record.total_score,
                value_score=record.value_score,
                growth_score=record.growth_score,
                quality_score=record.quality_score,
                momentum_score=record.momentum_score,
                rank=record.rank or 0,
                in_top20=record.in_top20,
            )

        loop = asyncio.new_event_loop()
        loop.run_until_complete(check_and_dispatch(db, results, old_scores_map, today))
        loop.close()
    except Exception as e:
        logger.error(f"Notification dispatch failed: {e}")

    summary = {
        "date": today.isoformat(),
        "tickers_fetched": len(fundamentals),
        "tickers_scored": len(results),
        "top20": [r.ticker for r in results if r.in_top20],
    }
    logger.info(f"Scan complete: {summary}")
    return summary


async def send_daily_summary_async(db: Session):
    """Send the daily summary notification via Telegram and WebSocket."""
    from app.crud import scores as crud_scores, stocks as crud_stocks
    from app.api.settings import _load_settings
    from app.notifications.telegram_bot import send_message, format_leaderboard_message
    from app.notifications.ws_manager import manager as ws_manager
    from app.schemas.score import LeaderboardItem

    try:
        settings = _load_settings()
        top_records = crud_scores.get_leaderboard(db, limit=10)
        items = []
        for rec in top_records:
            stock = crud_stocks.get_stock(db, rec.ticker)
            snap = crud_stocks.get_latest_snapshot(db, rec.ticker)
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
                price=snap.price if snap else None,
                pe_ratio=snap.pe_ratio if snap else None,
                revenue_growth_yoy=snap.revenue_growth_yoy if snap else None,
                roe=snap.roe if snap else None,
                score_date=rec.score_date,
            ))

        message = format_leaderboard_message(items)

        if settings.telegram_bot_token and settings.telegram_chat_id:
            await send_message(settings.telegram_bot_token, settings.telegram_chat_id, message)

        await ws_manager.send_notification(
            notification_type="daily_summary",
            title="Résumé Quotidien",
            message=f"Top {len(items)} actions PEA-PME mises à jour",
            data={"top_tickers": [i.ticker for i in items]},
        )
    except Exception as e:
        logger.error(f"Daily summary failed: {e}")


def create_scheduler(app=None) -> AsyncIOScheduler:
    """Create and configure the APScheduler instance."""
    settings = get_settings()
    scheduler = AsyncIOScheduler(timezone=PARIS_TZ)

    # Main daily scan at market close
    scheduler.add_job(
        _scheduled_scan_job,
        CronTrigger(
            hour=settings.scan_hour,
            minute=settings.scan_minute,
            timezone=PARIS_TZ,
        ),
        id="daily_scan",
        replace_existing=True,
        name="Daily PEA-PME Scan",
    )

    # Daily summary notification
    scheduler.add_job(
        _scheduled_summary_job,
        CronTrigger(
            hour=settings.summary_hour,
            minute=settings.summary_minute,
            timezone=PARIS_TZ,
        ),
        id="daily_summary",
        replace_existing=True,
        name="Daily Summary Notification",
    )

    return scheduler


async def _scheduled_scan_job():
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, run_daily_scan_sync, db)
    finally:
        db.close()


async def _scheduled_summary_job():
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        await send_daily_summary_async(db)
    finally:
        db.close()
