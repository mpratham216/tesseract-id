"""Engine settings, loaded from `TESSERACT_*` environment variables. No secrets live here."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Non-secret runtime configuration."""

    model_config = SettingsConfigDict(env_prefix="TESSERACT_")

    env: str = "local"
    log_level: str = "INFO"
