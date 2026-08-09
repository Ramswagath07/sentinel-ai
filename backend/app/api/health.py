from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db
from app.models.system import DataSourceStatus

router = APIRouter(tags=["health"])
settings = get_settings()


@router.get("/health")
def health():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "env": settings.ENV,
        "time": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/data-health")
def data_health(db: Session = Depends(get_db)):
    rows = db.query(DataSourceStatus).all()
    return {
        "sources": [
            {
                "source": r.source,
                "status": r.status,
                "last_success_at": r.last_success_at,
                "last_attempt_at": r.last_attempt_at,
                "records_received": r.records_received,
                "records_inserted": r.records_inserted,
                "duplicates": r.duplicates,
                "last_error": r.last_error,
            }
            for r in rows
        ]
    }
