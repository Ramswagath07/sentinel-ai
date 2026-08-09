"""
Central application configuration.

All configurable values (refresh intervals, feature toggles, secrets, API
base URLs) are loaded from environment variables / .env so that nothing is
hardcoded and behavior can change per-deployment without touching code.
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- App ---
    APP_NAME: str = "SentinelAI"
    ENV: str = "development"

    # --- Database ---
    DATABASE_URL: str = "sqlite:///./sentinel.db"

    # --- Auth ---
    JWT_SECRET: str = "insecure-dev-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    # --- Default location: Chennai, India ---
    DEFAULT_LOCATION_NAME: str = "Chennai"
    DEFAULT_LOCATION_COUNTRY: str = "India"
    DEFAULT_LOCATION_LAT: float = 13.0827
    DEFAULT_LOCATION_LON: float = 80.2707

    # --- Data source toggles ---
    USGS_ENABLED: bool = True
    OPEN_METEO_ENABLED: bool = True
    OPENAQ_ENABLED: bool = True
    EONET_ENABLED: bool = True

    # --- Refresh intervals (seconds) ---
    USGS_REFRESH_SECONDS: int = 300
    WEATHER_REFRESH_SECONDS: int = 600
    AIR_QUALITY_REFRESH_SECONDS: int = 900
    EONET_REFRESH_SECONDS: int = 900

    # --- External API base URLs ---
    USGS_FEED_BASE_URL: str = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary"
    OPEN_METEO_BASE_URL: str = "https://api.open-meteo.com/v1/forecast"
    OPENAQ_BASE_URL: str = "https://api.openaq.org/v3"
    EONET_BASE_URL: str = "https://eonet.gsfc.nasa.gov/api/v3"
    OPENAQ_API_KEY: str = ""

    # --- Networking ---
    HTTP_TIMEOUT_SECONDS: int = 10
    HTTP_MAX_RETRIES: int = 3

    # --- Mock mode ---
    USE_MOCK_DATA: bool = False

    # --- CORS ---
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton so we don't re-parse env on every call."""
    return Settings()
