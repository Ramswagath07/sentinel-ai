"""
Import every model module here so that a single `import app.models` (done
once at startup in main.py) registers all tables on Base.metadata before
`create_all()` runs. This avoids having to remember to import each model
file individually elsewhere.
"""
from app.models.user import User, Location          # noqa: F401
from app.models.earthquake import Earthquake          # noqa: F401
from app.models.environment import (                  # noqa: F401
    WeatherObservation,
    AirQualityObservation,
    NaturalEvent,
)
from app.models.risk import RiskScore, Anomaly, ModelPrediction  # noqa: F401
from app.models.system import DataSourceStatus, SystemLog        # noqa: F401
