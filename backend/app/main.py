import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import create_tables
from app.scheduler.jobs import create_scheduler
from app.api import stocks, scores, watchlist, alerts, settings, scanner, ws
from app.config import get_settings

cfg = get_settings()

_log_file = "/Users/alielmufti/Documents/Projects/small-caps-scanner/scanner.log"
_formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
_file_handler = logging.FileHandler(_log_file, encoding="utf-8")
_file_handler.setFormatter(_formatter)
_stream_handler = logging.StreamHandler()
_stream_handler.setFormatter(_formatter)

logging.basicConfig(
    level=getattr(logging, cfg.log_level.upper(), logging.INFO),
    handlers=[_file_handler, _stream_handler],
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting PEA-PME Scanner API...")
    create_tables()
    scheduler = create_scheduler(app)
    scheduler.start()
    app.state.scheduler = scheduler
    logger.info("Scheduler started. Next jobs:")
    for job in scheduler.get_jobs():
        logger.info(f"  {job.name}: {job.next_run_time}")
    yield
    # Shutdown
    logger.info("Shutting down scheduler...")
    scheduler.shutdown(wait=False)


app = FastAPI(
    title="PEA-PME Small Caps Scanner",
    description="Automated scanner for French PEA-PME eligible small-cap stocks",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(stocks.router, prefix="/api/v1/stocks", tags=["stocks"])
app.include_router(scores.router, prefix="/api/v1/scores", tags=["scores"])
app.include_router(watchlist.router, prefix="/api/v1/watchlist", tags=["watchlist"])
app.include_router(alerts.router, prefix="/api/v1/alerts", tags=["alerts"])
app.include_router(settings.router, prefix="/api/v1/settings", tags=["settings"])
app.include_router(scanner.router, prefix="/api/v1/scanner", tags=["scanner"])

# WebSocket
app.include_router(ws.router)


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "service": "pea-pme-scanner"}
