"""
Notification dispatcher: compares old vs new scores and fires alerts.
"""

import logging
from datetime import date
from typing import Optional
from sqlalchemy.orm import Session

from app.scoring.engine import ScoreResult
from app.crud import alerts as crud_alerts, watchlist as crud_wl, stocks as crud_stocks
from app.notifications.ws_manager import manager as ws_manager
from app.notifications.telegram_bot import send_message, format_alert_message

logger = logging.getLogger(__name__)

SCORE_CHANGE_THRESHOLD = 15.0


async def _dispatch_notification(
    db: Session,
    ticker: str,
    alert_type: str,
    message: str,
    old_score: Optional[float] = None,
    new_score: Optional[float] = None,
    rank: Optional[int] = None,
):
    """Send notification via WebSocket and optionally Telegram."""
    from app.api.settings import _load_settings

    settings = _load_settings()

    # WebSocket broadcast
    sent_ws = False
    try:
        await ws_manager.send_notification(
            notification_type=alert_type,
            title=_alert_title(alert_type),
            message=message,
            ticker=ticker,
            data={"old_score": old_score, "new_score": new_score, "rank": rank},
        )
        sent_ws = True
    except Exception as e:
        logger.warning(f"WebSocket dispatch failed: {e}")

    # Telegram
    sent_tg = False
    if settings.telegram_bot_token and settings.telegram_chat_id:
        try:
            sent_tg = await send_message(
                token=settings.telegram_bot_token,
                chat_id=settings.telegram_chat_id,
                text=message,
            )
        except Exception as e:
            logger.warning(f"Telegram dispatch failed: {e}")

    # Log to history
    crud_alerts.log_alert_history(
        db,
        ticker=ticker,
        alert_type=alert_type,
        message=message,
        sent_telegram=sent_tg,
        sent_websocket=sent_ws,
    )


def _alert_title(alert_type: str) -> str:
    return {
        "top20_entry": "Nouveau Top 20",
        "score_change": "Changement de Score",
        "price_target": "Objectif de Prix Atteint",
        "daily_summary": "Résumé Quotidien",
    }.get(alert_type, "Alerte")


async def check_and_dispatch(
    db: Session,
    new_scores: list[ScoreResult],
    old_scores: dict[str, ScoreResult],
    today: Optional[date] = None,
):
    """
    Compare new vs old scores and dispatch relevant notifications.

    Args:
        db: DB session
        new_scores: freshly computed ScoreResult list
        old_scores: dict[ticker -> previous ScoreResult] (may be empty)
        today: date for context (defaults to date.today())
    """
    if today is None:
        today = date.today()

    old_top20 = {ticker for ticker, r in old_scores.items() if r.in_top20}
    new_top20_map = {r.ticker: r for r in new_scores if r.in_top20}

    for ticker, result in new_top20_map.items():
        stock = crud_stocks.get_stock(db, ticker)
        name = stock.name if stock else None

        # 1. Top-20 entry alert
        if ticker not in old_top20:
            old_rec = old_scores.get(ticker)
            msg = format_alert_message(
                "top20_entry", ticker, name,
                old_score=old_rec.total_score if old_rec else None,
                new_score=result.total_score,
                rank=result.rank,
            )
            await _dispatch_notification(db, ticker, "top20_entry", msg,
                                          new_score=result.total_score, rank=result.rank)

        # 2. Score change alert (even outside top 20)
    for result in new_scores:
        old = old_scores.get(result.ticker)
        if old and old.total_score is not None and result.total_score is not None:
            delta = abs(result.total_score - old.total_score)
            if delta >= SCORE_CHANGE_THRESHOLD:
                stock = crud_stocks.get_stock(db, result.ticker)
                name = stock.name if stock else None
                msg = format_alert_message(
                    "score_change", result.ticker, name,
                    old_score=old.total_score,
                    new_score=result.total_score,
                )
                await _dispatch_notification(
                    db, result.ticker, "score_change", msg,
                    old_score=old.total_score, new_score=result.total_score,
                )

    # 3. Price target alerts from watchlist
    watchlist = crud_wl.get_all(db)
    scores_map = {r.ticker: r for r in new_scores}
    for entry in watchlist:
        from app.crud.stocks import get_latest_snapshot
        snap = get_latest_snapshot(db, entry.ticker)
        if not snap or not snap.price:
            continue
        price = snap.price
        stock = crud_stocks.get_stock(db, entry.ticker)
        name = stock.name if stock else None

        if entry.price_alert_above and price >= entry.price_alert_above:
            msg = (
                f"🎯 <b>{entry.ticker}</b> ({name or entry.ticker}) a dépassé "
                f"<b>{entry.price_alert_above:.2f}€</b>! Prix actuel: {price:.2f}€"
            )
            await _dispatch_notification(db, entry.ticker, "price_target", msg)

        if entry.price_alert_below and price <= entry.price_alert_below:
            msg = (
                f"⚠️ <b>{entry.ticker}</b> ({name or entry.ticker}) est tombé sous "
                f"<b>{entry.price_alert_below:.2f}€</b>! Prix actuel: {price:.2f}€"
            )
            await _dispatch_notification(db, entry.ticker, "price_target", msg)
