from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator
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
    RESEND_API_KEY: str = ""
    RESEND_FROM: str = ""
    ADMIN_IDS: str = ""
    VERIFICATION_CODE_EXPIRY_MINUTES: int = 15
    VERIFICATION_RESEND_COOLDOWN_SECONDS: int = 60
    VERIFICATION_MAX_ATTEMPTS: int = 5
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    @field_validator("ADMIN_IDS", mode="before")
    @classmethod
    def _admin_ids_str(cls, v):
        if v is None:
            return ""
        if isinstance(v, (list, tuple)):
            return ",".join(str(i) for i in v)
        return str(v)

    @property
    def is_prod(self) -> bool:
        """Whether the app runs in production mode."""
        return self.ENV == "prod"

    @property
    def admin_id_list(self) -> list[int]:
        """Parsed admin Telegram user ids from ADMIN_IDS."""
        if not self.ADMIN_IDS.strip():
            return []
        return [int(x.strip()) for x in self.ADMIN_IDS.split(",") if x.strip()]


configs = ConfigSettings()  # type: ignore[call-arg]
