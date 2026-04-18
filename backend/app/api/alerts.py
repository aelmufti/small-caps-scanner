from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud import alerts as crud_alerts
from app.schemas.alert import AlertCreate, AlertRead, AlertHistoryRead

router = APIRouter()

VALID_TYPES = {"top20_entry", "score_change", "price_target", "daily_summary"}


@router.get("", response_model=list[AlertRead])
def list_alerts(db: Session = Depends(get_db)):
    return crud_alerts.get_all_alerts(db, is_active=True)


@router.post("", response_model=AlertRead, status_code=201)
def create_alert(body: AlertCreate, db: Session = Depends(get_db)):
    if body.alert_type not in VALID_TYPES:
        raise HTTPException(status_code=400, detail=f"Invalid alert_type. Must be one of {VALID_TYPES}")
    return crud_alerts.create_alert(
        db,
        ticker=body.ticker.upper() if body.ticker else None,
        alert_type=body.alert_type,
        threshold=body.threshold,
        direction=body.direction,
    )


@router.delete("/{alert_id}", status_code=204)
def delete_alert(alert_id: int, db: Session = Depends(get_db)):
    deleted = crud_alerts.deactivate_alert(db, alert_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Alert {alert_id} not found")


@router.get("/history", response_model=list[AlertHistoryRead])
def get_alert_history(ticker: Optional[str] = None, limit: int = 50, db: Session = Depends(get_db)):
    return crud_alerts.get_alert_history(db, ticker=ticker, limit=limit)
