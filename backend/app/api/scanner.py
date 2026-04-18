import threading
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db

router = APIRouter()

_scan_lock = threading.Lock()
_scan_status = {"running": False, "last_run": None, "last_result": None}


@router.post("/run")
def trigger_scan(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    if not _scan_lock.acquire(blocking=False):
        return {"status": "already_running", "message": "Scan already in progress"}
    _scan_lock.release()
    if _scan_status["running"]:
        return {"status": "already_running", "message": "Scan already in progress"}
    background_tasks.add_task(_run_scan)
    return {"status": "started", "message": "Scan started in background"}


@router.get("/status")
def get_scan_status():
    return _scan_status


def _run_scan():
    """Execute the full scan pipeline synchronously (runs in background thread)."""
    import logging
    from datetime import datetime
    from app.database import SessionLocal
    from app.scheduler.jobs import run_daily_scan_sync

    logger = logging.getLogger(__name__)
    if not _scan_lock.acquire(blocking=False):
        logger.warning("Scan already running — skipping duplicate trigger")
        return
    _scan_status["running"] = True
    try:
        db = SessionLocal()
        result = run_daily_scan_sync(db)
        _scan_status["last_result"] = result
        _scan_status["last_run"] = datetime.utcnow().isoformat()
        logger.info(f"Manual scan completed: {result}")
    except Exception as e:
        logger.error(f"Manual scan failed: {e}")
        _scan_status["last_result"] = {"error": str(e)}
    finally:
        _scan_status["running"] = False
        _scan_lock.release()
        try:
            db.close()
        except Exception:
            pass
