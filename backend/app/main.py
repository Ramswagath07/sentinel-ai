"""
SentinelAI backend entrypoint.

Phase 1-3 scope: app bootstrap, DB table creation, CORS, /health,
/data-health, and the first fully-wired live ingestion pipeline (USGS
earthquakes) with its API endpoints. Weather / air quality / EONET
ingestion, the risk engine, ML, and auth land in subsequent phases.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.logging_config import configure_logging
from app.db.session import Base, engine
import app.models  # noqa: F401  (registers all tables on Base.metadata)
from app.api import earthquakes, health

configure_logging()
logger = logging.getLogger("main")
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("%s started. DB tables ensured at %s", settings.APP_NAME, settings.DATABASE_URL)
    yield
    logger.info("%s shutting down.", settings.APP_NAME)


app = FastAPI(
    title=settings.APP_NAME,
    description="Real-Time Urban Risk & Disaster Intelligence Platform. "
    "Provides analytical risk indicators and anomaly detection — it does "
    "NOT predict earthquakes or guarantee the occurrence of disasters.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(earthquakes.router)
