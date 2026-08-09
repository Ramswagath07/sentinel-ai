from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class EarthquakeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    source_event_id: str
    magnitude: Optional[float]
    place: Optional[str]
    depth_km: Optional[float]
    latitude: float
    longitude: float
    event_time: datetime
    tsunami: bool
    alert_level: Optional[str]
    event_type: Optional[str]
    url: Optional[str]


class IngestionStats(BaseModel):
    source: str
    records_received: int
    records_inserted: int
    duplicates: int
    rejected: int = 0
    status: str
    timestamp: str
