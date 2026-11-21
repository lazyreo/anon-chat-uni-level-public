from typing import Literal, Optional

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseModel):
    """Postgres settings via DATABASE__NAME, DATABASE__URL."""

    name: str = "tg_bot"
    url: Optional[str] = None


class ConfigSettings(BaseSettings):
    """Load from `.env`; use `DATABASE__*` for nested database fields."""

    API_ID: int
    API_HASH: str
    BOT_TOKEN: str
    OWNER_ID: int
    LOG_CHANNEL: int
    LOG_LEVEL: str = "INFO"
    ENV: Literal["dev", "prod"] = "dev"
    BASE_DOMAIN: str = "example.com"
    REDIRECT_PORT: int = 8000
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    @property
    def is_prod(self) -> bool:
        """Whether the app runs in production mode."""
        return self.ENV == "prod"


configs = ConfigSettings()  # type: ignore[call-arg]
