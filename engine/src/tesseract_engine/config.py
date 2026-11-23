"""Engine settings, loaded from `TESSERACT_*` environment variables. No secrets live here."""

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Non-secret runtime configuration."""

    model_config = SettingsConfigDict(env_prefix="TESSERACT_")

    env: Literal["local", "ci", "dev", "prod"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"



RED_CHECK = {"deliberately":"badly formatted"}
