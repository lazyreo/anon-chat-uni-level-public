from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import with_session
from model import BotSetting


class BotSettingsRepository:
    @with_session
    async def get(self, key: str, default: str = "", session: AsyncSession = None) -> str:
        """Read a bot setting value."""
        result = await session.execute(
            select(BotSetting).where(BotSetting.key == key)
        )
        row = result.scalar_one_or_none()
        return row.value if row else default

    @with_session
    async def set(self, key: str, value: str, session: AsyncSession = None) -> None:
        """Upsert a bot setting."""
        result = await session.execute(
            select(BotSetting).where(BotSetting.key == key)
        )
        row = result.scalar_one_or_none()
        if row:
            row.value = value
        else:
            session.add(BotSetting(key=key, value=value))
        await session.commit()

    @with_session
    async def registrations_paused(
        self, session: AsyncSession = None
    ) -> bool:
        """Whether new signups are paused."""
        val = await self.get("registrations_paused", "false", session=session)
        return val.lower() in ("true", "1", "yes")


bot_settings_repository = BotSettingsRepository()