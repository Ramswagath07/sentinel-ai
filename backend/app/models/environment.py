from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Index, Integer, String, UniqueConstraint

from app.db.session import Base


class WeatherObservation(Base):
    """
    One row per (location, observation timestamp) from Open-Meteo. Missing
    fields (e.g. gusts not returned for a location) are left nullable rather
    than fabricated — spec Section 31, rule 1: "Never fabricate data."
    """
    __tablename__ = "weather_observations"

    id = Column(Integer, primary_key=True, index=True)

    source = Column(String(32), nullable=False, default="Open-Meteo")
    location_id = Column(Integer, nullable=True, index=True)
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)

    observed_at = Column(DateTime, nullable=False, index=True)

    temperature_c = Column(Float, nullable=True)
    apparent_temperature_c = Column(Float, nullable=True)
    relative_humidity_pct = Column(Float, nullable=True)
    precipitation_mm = Column(Float, nullable=True)
    rain_mm = Column(Float, nullable=True)
    wind_speed_kmh = Column(Float, nullable=True)
    wind_direction_deg = Column(Float, nullable=True)
    wind_gusts_kmh = Column(Float, nullable=True)
    pressure_hpa = Column(Float, nullable=True)
    cloud_cover_pct = Column(Float, nullable=True)
    weather_code = Column(Integer, nullable=True)

    ingested_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        UniqueConstraint("latitude", "longitude", "observed_at", name="uq_weather_loc_time"),
    )


class AirQualityObservation(Base):
    """
    One row per (sensor location, measurement timestamp) from OpenAQ.
    Locations without an active sensor simply produce no rows here — the
    API layer must report that explicitly rather than inventing a value.
    """
    __tablename__ = "air_quality_observations"

    id = Column(Integer, primary_key=True, index=True)

    source = Column(String(32), nullable=False, default="OpenAQ")
    source_sensor_id = Column(String(64), nullable=True, index=True)
    station_name = Column(String(255), nullable=True)
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)

    measured_at = Column(DateTime, nullable=False, index=True)

    pm25 = Column(Float, nullable=True)
    pm10 = Column(Float, nullable=True)
    no2 = Column(Float, nullable=True)
    o3 = Column(Float, nullable=True)
    co = Column(Float, nullable=True)
    so2 = Column(Float, nullable=True)

    ingested_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "source_sensor_id", "measured_at", name="uq_airquality_sensor_time"
        ),
        Index("ix_airquality_loc", "latitude", "longitude"),
    )


class NaturalEvent(Base):
    """One row per NASA EONET event (wildfire, storm, flood, etc.)."""
    __tablename__ = "natural_events"

    id = Column(Integer, primary_key=True, index=True)

    source = Column(String(32), nullable=False, default="NASA EONET")
    source_event_id = Column(String(64), nullable=False, index=True)

    title = Column(String(500), nullable=False)
    category = Column(String(100), nullable=True, index=True)
    status = Column(String(20), nullable=True)  # open / closed
    description = Column(String(2000), nullable=True)
    source_url = Column(String(500), nullable=True)

    latitude = Column(Float, nullable=True, index=True)
    longitude = Column(Float, nullable=True, index=True)
    event_date = Column(DateTime, nullable=True, index=True)

    ingested_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        UniqueConstraint("source", "source_event_id", name="uq_event_source_id"),
    )
