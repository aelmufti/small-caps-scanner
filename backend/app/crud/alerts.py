from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from app.models.alert import Alert, AlertHistory


def get_all_alerts(db: Session, is_active: bool = True) -> list[Alert]:
    return db.query(Alert).filter(Alert.is_active == is_active).all()


def get_alert(db: Session, alert_id: int) -> Optional[Alert]:
    return db.query(Alert).filter(Alert.id == alert_id).first()


def create_alert(db: Session, ticker: Optional[str], alert_type: str,
                 threshold: Optional[float] = None, direction: Optional[str] = None) -> Alert:
    alert = Alert(
        ticker=ticker,
        alert_type=alert_type,
        threshold=threshold,
        direction=direction,
        is_active=True,
        created_at=datetime.utcnow(),
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def deactivate_alert(db: Session, alert_id: int) -> bool:
    alert = get_alert(db, alert_id)
    if not alert:
        return False
    alert.is_active = False
    db.commit()
    return True


def log_alert_history(
    db: Session,
    ticker: Optional[str],
    alert_type: str,
    message: str,
    alert_id: Optional[int] = None,
    sent_telegram: bool = False,
    sent_websocket: bool = False,
) -> AlertHistory:
    history = AlertHistory(
        alert_id=alert_id,
        ticker=ticker,
        alert_type=alert_type,
        triggered_at=datetime.utcnow(),
        message=message,
        sent_telegram=sent_telegram,
        sent_websocket=sent_websocket,
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    return history


def get_alert_history(
    db: Session,
    ticker: Optional[str] = None,
    limit: int = 50,
) -> list[AlertHistory]:
    q = db.query(AlertHistory)
    if ticker:
        q = q.filter(AlertHistory.ticker == ticker)
    return q.order_by(AlertHistory.triggered_at.desc()).limit(limit).all()
