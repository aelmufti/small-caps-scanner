"""Telegram notification helpers using python-telegram-bot."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


async def send_message(token: str, chat_id: str, text: str) -> bool:
    """Send a plain text message via Telegram Bot API."""
    if not token or not chat_id:
        logger.warning("Telegram not configured, skipping notification")
        return False
    try:
        import telegram
        bot = telegram.Bot(token=token)
        await bot.send_message(
            chat_id=chat_id,
            text=text,
            parse_mode="HTML",
        )
        return True
    except Exception as e:
        logger.error(f"Telegram send failed: {e}")
        return False


def format_leaderboard_message(top_items: list) -> str:
    """Format top stocks as a Telegram message (HTML)."""
    lines = ["<b>📊 PEA-PME Scanner — Top Picks du Jour</b>\n"]
    for item in top_items[:10]:
        score_emoji = "🟢" if item.total_score >= 75 else "🟡" if item.total_score >= 60 else "🟠"
        name = (item.name or item.ticker)[:25]
        lines.append(
            f"{score_emoji} <b>{item.ticker}</b> ({name}) — Score: <b>{item.total_score:.0f}/100</b>"
        )
        if item.pe_ratio:
            lines.append(f"   P/E: {item.pe_ratio:.1f}x | ROE: {(item.roe or 0)*100:.1f}%")
    lines.append(f"\n📅 Prochain scan : 17h35 (heure de Paris)")
    return "\n".join(lines)


def format_alert_message(
    alert_type: str,
    ticker: str,
    name: Optional[str],
    old_score: Optional[float],
    new_score: Optional[float],
    rank: Optional[int] = None,
    message_override: Optional[str] = None,
) -> str:
    """Format an alert notification message."""
    if message_override:
        return message_override

    label = name or ticker
    if alert_type == "top20_entry":
        return (
            f"🚀 <b>{ticker}</b> ({label}) vient d'entrer dans le <b>Top 20</b>!\n"
            f"Score: <b>{new_score:.0f}/100</b> | Rang: #{rank}"
        )
    elif alert_type == "score_change":
        direction = "↑" if (new_score or 0) > (old_score or 0) else "↓"
        delta = abs((new_score or 0) - (old_score or 0))
        return (
            f"📈 <b>{ticker}</b> ({label}) — Score {direction} de {delta:.0f} points\n"
            f"Ancien: {old_score:.0f} → Nouveau: <b>{new_score:.0f}/100</b>"
        )
    elif alert_type == "price_target":
        return f"🎯 <b>{ticker}</b> ({label}) a atteint votre objectif de prix!"
    else:
        return f"📌 Alerte {alert_type} pour {ticker}"
