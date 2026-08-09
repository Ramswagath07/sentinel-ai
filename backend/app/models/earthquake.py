from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Float, Index, Integer, String, Text, UniqueConstraint

from app.db.session import Base


class Earthquake(Base):
    """
    One row per USGS earthquake event. `source_event_id` (USGS's own event
    id, e.g. 'us7000abcd') is unique so re-ingesting the same feed window
    never creates duplicates (spec Section 5: "Prevent duplicate records.").
    """
    __tablename__ = "earthquakes"

    id = Column(Integer, primary_key=True, index=True)

    source = Column(String(32), nullable=False, default="USGS")
    source_event_id = Column(String(64), nullable=False, index=True)

    magnitude = Column(Float, nullable=True)  # nullable: USGS sometimes omits mag
    place = Column(String(255), nullable=True)
    depth_km = Column(Float, nullable=True)
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)

    event_time = Column(DateTime, nullable=False, index=True)  # when the quake occurred
    tsunami = Column(Boolean, default=False, nullable=False)
    alert_level = Column(String(16), nullable=True)  # green/yellow/orange/red
    event_type = Column(String(32), nullable=True, default="earthquake")
    url = Column(Text, nullable=True)

    ingested_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        UniqueConstraint("source", "source_event_id", name="uq_earthquake_source_event"),
        Index("ix_earthquake_time_mag", "event_time", "magnitude"),
    )
