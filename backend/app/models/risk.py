from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, JSON, String

from app.db.session import Base


class RiskScore(Base):
    """
    A single Environmental Risk Index computation for a location at a point
    in time. `components` stores the per-factor contribution breakdown (see
    spec Section 13) so the score is always explainable, never a black box.
    """
    __tablename__ = "risk_scores"

    id = Column(Integer, primary_key=True, index=True)

    location_id = Column(Integer, nullable=True, index=True)
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)

    computed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    score = Column(Float, nullable=False)          # 0-100
    category = Column(String(20), nullable=False)  # Very Low / Low / Moderate / High / Very High

    # Per-component contribution, e.g.
    # {"seismic": 9, "weather": 21, "air_quality": 18, "natural_events": 12, "anomaly": 8}
    components = Column(JSON, nullable=False)

    # Human-readable bullet explanations generated from the same components
    explanation = Column(JSON, nullable=True)


class Anomaly(Base):
    """Output of the Isolation Forest anomaly detector for a location/time."""
    __tablename__ = "anomalies"

    id = Column(Integer, primary_key=True, index=True)

    location_id = Column(Integer, nullable=True, index=True)
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)

    detected_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    is_anomalous = Column(Integer, nullable=False)  # 0/1 (SQLite-friendly boolean)
    anomaly_score = Column(Float, nullable=False)   # raw isolation-forest score
    features_used = Column(JSON, nullable=True)
    model_version = Column(String(32), nullable=True)


class ModelPrediction(Base):
    """Generic log of any ML model output, kept for auditability/versioning."""
    __tablename__ = "model_predictions"

    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(64), nullable=False)
    model_version = Column(String(32), nullable=False)
    location_id = Column(Integer, nullable=True, index=True)
    predicted_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    input_features = Column(JSON, nullable=True)
    output = Column(JSON, nullable=True)
