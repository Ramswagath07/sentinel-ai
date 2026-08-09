from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, JSON, String, Text

from app.db.session import Base


class DataSourceStatus(Base):
    """
    Latest known health of each ingestion source. Upserted after every
    ingestion run so the dashboard's ONLINE/DEGRADED/OFFLINE indicator
    (spec Section 2, item 12) reflects reality, not a static badge.
    """
    __tablename__ = "data_source_status"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(32), unique=True, nullable=False, index=True)  # USGS / Open-Meteo / OpenAQ / EONET
    status = Column(String(16), nullable=False, default="OFFLINE")  # ONLINE / DEGRADED / OFFLINE
    last_success_at = Column(DateTime, nullable=True)
    last_attempt_at = Column(DateTime, nullable=True)
    last_error = Column(Text, nullable=True)
    records_received = Column(Integer, default=0)
    records_inserted = Column(Integer, default=0)
    duplicates = Column(Integer, default=0)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class SystemLog(Base):
    """Structured application/ingestion log persisted for the Data Health page."""
    __tablename__ = "system_logs"

    id = Column(Integer, primary_key=True, index=True)
    level = Column(String(16), nullable=False)  # INFO / WARNING / ERROR
    component = Column(String(64), nullable=False, index=True)
    message = Column(Text, nullable=False)
    details = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
