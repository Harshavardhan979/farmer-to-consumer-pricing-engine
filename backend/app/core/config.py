from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    DATABASE_URL: str = ""
    JWT_SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    MODELS_DIR: str = "models"

    # External API keys (with backward-compatible aliases)
    DATA_GOV_API_KEY: str = Field(
        default="",
        validation_alias=AliasChoices("DATA_GOV_API_KEY", "MARKET_API_KEY"),
    )
    OPENWEATHER_API_KEY: str = Field(
        default="",
        validation_alias=AliasChoices("OPENWEATHER_API_KEY", "WEATHER_API_KEY"),
    )
    GOOGLE_MAPS_API_KEY: str = Field(
        default="",
        validation_alias=AliasChoices("GOOGLE_MAPS_API_KEY", "LOCATION_API_KEY"),
    )

    # Cache TTLs (seconds)
    MANDI_CACHE_TTL_SECONDS: int = 3600
    WEATHER_CACHE_TTL_SECONDS: int = 600
    ROUTE_CACHE_TTL_SECONDS: int = 1800

    # Freshness model preprocessing (provisional — validate against training pipeline)
    FRESHNESS_PREPROCESSING_MODE: str = "divide_255"

    # Transport cost estimate when routing unavailable
    TRANSPORT_COST_PER_KM_INR: float = 12.0

    # HTTP client timeouts
    HTTP_TIMEOUT_SECONDS: float = 10.0

    @property
    def models_path(self) -> Path:
        path = Path(self.MODELS_DIR)
        if not path.is_absolute():
            path = BACKEND_ROOT / path
        return path


settings = Settings()
