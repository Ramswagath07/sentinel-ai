"""
USGS Earthquake ingestion module.

Pulls the real-time public GeoJSON feed from earthquake.usgs.gov, validates
every record, normalizes fields, deduplicates against existing rows, and
returns ingestion statistics. No data is fabricated: fields missing from the
USGS payload are stored as NULL rather than guessed.

Feed reference: https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/
Valid <period>.geojson values: hour, day, week, month  (we call these
"1h" / "24h" / "7d" / "30d" at the API layer and map them here).
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, Literal

import httpx
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.earthquake import Earthquake
from app.models.system import DataSourceStatus, SystemLog

logger = logging.getLogger("ingestion.usgs")
settings = get_settings()

FeedWindow = Literal["hour", "day", "week", "month"]

_VALID_WINDOWS = {"hour", "day", "week", "month"}


def _feed_url(feed_type: str, window: FeedWindow) -> str:
    """
    feed_type: 'significant', '4.5', '2.5', '1.0', or 'all' (USGS magnitude
    tiers). We default to 'all' so small local quakes near the selected
    location aren't dropped.
    """
    return f"{settings.USGS_FEED_BASE_URL}/{feed_type}_{window}.geojson"


def _validate_and_normalize(feature: Dict[str, Any]) -> Dict[str, Any] | None:
    """
    Validate a single GeoJSON feature against the rules in spec Section 8:
    - magnitude must be numeric (nullable is allowed, USGS sometimes omits it)
    - latitude in [-90, 90], longitude in [-180, 180]
    - timestamp must be a valid epoch ms integer
    Returns a normalized dict, or None if the record is invalid and must be
    rejected (never silently dropped — caller logs the rejection).
    """
    try:
        props = feature.get("properties") or {}
        geom = feature.get("geometry") or {}
        coords = geom.get("coordinates")
        event_id = feature.get("id")

        if not event_id or not coords or len(coords) < 2:
            return None

        lon, lat = coords[0], coords[1]
        depth_km = coords[2] if len(coords) > 2 else None

        if lat is None or lon is None:
            return None
        lat, lon = float(lat), float(lon)
        if not (-90.0 <= lat <= 90.0) or not (-180.0 <= lon <= 180.0):
            return None

        time_ms = props.get("time")
        if time_ms is None:
            return None
        event_time = datetime.fromtimestamp(int(time_ms) / 1000.0, tz=timezone.utc)

        mag = props.get("mag")
        mag = float(mag) if mag is not None else None

        return {
            "source_event_id": str(event_id),
            "magnitude": mag,
            "place": props.get("place"),
            "depth_km": float(depth_km) if depth_km is not None else None,
            "latitude": lat,
            "longitude": lon,
            "event_time": event_time,
            "tsunami": bool(props.get("tsunami", 0)),
            "alert_level": props.get("alert"),
            "event_type": props.get("type", "earthquake"),
            "url": props.get("url"),
        }
    except (TypeError, ValueError, KeyError) as exc:
        logger.warning("Rejected malformed USGS feature: %s", exc)
        return None


def _record_status(
    db: Session,
    *,
    status: str,
    received: int,
    inserted: int,
    duplicates: int,
    error: str | None = None,
) -> None:
    now = datetime.now(timezone.utc)
    row = db.query(DataSourceStatus).filter_by(source="USGS").one_or_none()
    if row is None:
        row = DataSourceStatus(source="USGS")
        db.add(row)
    row.status = status
    row.last_attempt_at = now
    if status != "OFFLINE":
        row.last_success_at = now
    row.last_error = error
    row.records_received = received
    row.records_inserted = inserted
    row.duplicates = duplicates
    db.commit()


def ingest_usgs_earthquakes(
    db: Session,
    window: FeedWindow = "day",
    feed_type: str = "all",
) -> Dict[str, Any]:
    """
    Fetch, validate, and store USGS earthquake events. Returns an ingestion
    statistics dict matching the schema in spec Section 6.
    """
    if window not in _VALID_WINDOWS:
        raise ValueError(f"window must be one of {_VALID_WINDOWS}, got {window!r}")

    if not settings.USGS_ENABLED:
        return {
            "source": "USGS",
            "records_received": 0,
            "records_inserted": 0,
            "duplicates": 0,
            "status": "disabled",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    url = _feed_url(feed_type, window)
    received = 0
    inserted = 0
    duplicates = 0
    rejected = 0
    status = "success"
    error_msg = None

    try:
        with httpx.Client(timeout=settings.HTTP_TIMEOUT_SECONDS) as client:
            last_exc = None
            resp = None
            for attempt in range(1, settings.HTTP_MAX_RETRIES + 1):
                try:
                    resp = client.get(url)
                    resp.raise_for_status()
                    last_exc = None
                    break
                except (httpx.TimeoutException, httpx.HTTPStatusError, httpx.TransportError) as exc:
                    last_exc = exc
                    logger.warning("USGS fetch attempt %d/%d failed: %s", attempt, settings.HTTP_MAX_RETRIES, exc)
            if last_exc is not None:
                raise last_exc

        payload = resp.json()
        features = payload.get("features", [])
        received = len(features)

        for feature in features:
            record = _validate_and_normalize(feature)
            if record is None:
                rejected += 1
                continue

            existing = (
                db.query(Earthquake)
                .filter_by(source="USGS", source_event_id=record["source_event_id"])
                .one_or_none()
            )
            if existing is not None:
                duplicates += 1
                continue

            db.add(Earthquake(source="USGS", **record))
            try:
                db.flush()
                inserted += 1
            except IntegrityError:
                db.rollback()
                duplicates += 1

        db.commit()

        if rejected > 0:
            status = "success_with_rejections"
        logger.info(
            "USGS ingestion: received=%d inserted=%d duplicates=%d rejected=%d",
            received, inserted, duplicates, rejected,
        )

    except Exception as exc:  # noqa: BLE001 - must never crash the app, only report failure
        status = "failure"
        error_msg = str(exc)
        logger.error("USGS ingestion failed: %s", exc)
        db.add(SystemLog(level="ERROR", component="ingestion.usgs", message=error_msg))
        db.commit()

    _record_status(
        db,
        status="ONLINE" if status.startswith("success") else "OFFLINE",
        received=received,
        inserted=inserted,
        duplicates=duplicates,
        error=error_msg,
    )

    return {
        "source": "USGS",
        "records_received": received,
        "records_inserted": inserted,
        "duplicates": duplicates,
        "rejected": rejected,
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
