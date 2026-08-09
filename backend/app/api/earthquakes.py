import math
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.ingestion.usgs import ingest_usgs_earthquakes
from app.models.earthquake import Earthquake
from app.schemas.earthquake import EarthquakeOut, IngestionStats

router = APIRouter(prefix="/earthquakes", tags=["earthquakes"])


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


@router.get("", response_model=List[EarthquakeOut])
def list_earthquakes(
    min_magnitude: Optional[float] = Query(None, ge=0),
    limit: int = Query(200, le=1000),
    db: Session = Depends(get_db),
):
    q = db.query(Earthquake)
    if min_magnitude is not None:
        q = q.filter(Earthquake.magnitude >= min_magnitude)
    q = q.order_by(Earthquake.event_time.desc()).limit(limit)
    return q.all()


@router.get("/nearby", response_model=List[EarthquakeOut])
def nearby_earthquakes(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(500, gt=0, le=20000),
    limit: int = Query(200, le=1000),
    db: Session = Depends(get_db),
):
    """Filter earthquakes within radius_km of (lat, lon) using the haversine formula."""
    all_rows = db.query(Earthquake).order_by(Earthquake.event_time.desc()).limit(2000).all()
    nearby = [
        row for row in all_rows
        if _haversine_km(lat, lon, row.latitude, row.longitude) <= radius_km
    ]
    return nearby[:limit]


@router.post("/refresh", response_model=IngestionStats)
def refresh_earthquakes(
    window: str = Query("day", pattern="^(hour|day|week|month)$"),
    db: Session = Depends(get_db),
):
    """Manually trigger a live USGS ingestion run ('Refresh Now' button)."""
    stats = ingest_usgs_earthquakes(db, window=window)
    return stats
