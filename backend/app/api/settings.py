import json
import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

SETTINGS_FILE = "data/app_settings.json"


class AppSettings(BaseModel):
    telegram_bot_token: Optional[str] = ""
    telegram_chat_id: Optional[str] = ""
    notification_top20_entry: bool = True
    notification_score_change: bool = True
    notification_daily_summary: bool = True
    daily_summary_hour: int = 18
    daily_summary_minute: int = 0


def _load_settings() -> AppSettings:
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE) as f:
            return AppSettings(**json.load(f))
    # Fall back to env-based defaults
    from app.config import get_settings
    cfg = get_settings()
    return AppSettings(
        telegram_bot_token=cfg.telegram_bot_token,
        telegram_chat_id=cfg.telegram_chat_id,
    )


def _save_settings(settings: AppSettings):
    os.makedirs("data", exist_ok=True)
    with open(SETTINGS_FILE, "w") as f:
        json.dump(settings.model_dump(), f, indent=2)


@router.get("", response_model=AppSettings)
def get_settings():
    return _load_settings()


@router.post("", response_model=AppSettings)
def save_settings(body: AppSettings):
    _save_settings(body)
    return body


@router.post("/telegram/test")
async def test_telegram(db=None):
    settings = _load_settings()
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        raise HTTPException(status_code=400, detail="Telegram token or chat ID not configured")
    try:
        from app.notifications.telegram_bot import send_message
        await send_message(
            token=settings.telegram_bot_token,
            chat_id=settings.telegram_chat_id,
            text="✅ PEA-PME Scanner — connexion Telegram réussie!",
        )
        return {"status": "ok", "message": "Test message sent successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Telegram error: {e}")
