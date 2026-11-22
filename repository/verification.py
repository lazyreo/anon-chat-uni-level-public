from datetime import datetime, timezone

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import with_session
from model import VerificationCode


def _utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _seconds_since(timestamp: datetime) -> float:
    if timestamp.tzinfo is not None:
        timestamp = timestamp.astimezone(timezone.utc).replace(tzinfo=None)
    return max(0.0, (_utc_now() - timestamp).total_seconds())


class VerificationRepository:
    @with_session
    async def get_active_for_user(
        self, user_id: int, session: AsyncSession = None
    ) -> VerificationCode | None:
        """Return the latest non-expired verification row for a user."""
        result = await session.execute(
            select(VerificationCode)
            .where(VerificationCode.user_id == user_id)
            .order_by(VerificationCode.id.desc())
            .limit(1)
        )
        row = result.scalar_one_or_none()
        if row and row.expires_at < _utc_now():
            return None
        return row

    @with_session
    async def create(
        self,
        user_id: int,
        email: str,
        code: str,
        expires_at: datetime,
        session: AsyncSession = None,
    ) -> VerificationCode:
        """Store a new verification code for the user."""
        await session.execute(
            delete(VerificationCode).where(VerificationCode.user_id == user_id)
        )
        now = _utc_now()
        row = VerificationCode(
            user_id=user_id,
            email=email,
            code=code,
            expires_at=expires_at,
            last_sent_at=now,
            created_at=now,
        )
        session.add(row)
        await session.commit()
        await session.refresh(row)
        return row

    @with_session
    async def increment_attempts(
        self, verification_id: int, session: AsyncSession = None
    ) -> int:
        """Bump failed attempt count and return the new total."""
        result = await session.execute(
            select(VerificationCode).where(VerificationCode.id == verification_id)
        )
        row = result.scalar_one_or_none()
        if not row:
            return 0
        row.attempts += 1
        await session.commit()
        return row.attempts

    @with_session
    async def touch_sent(
        self, verification_id: int, session: AsyncSession = None
    ) -> None:
        """Update last_sent_at after a resend."""
        result = await session.execute(
            select(VerificationCode).where(VerificationCode.id == verification_id)
        )
        row = result.scalar_one_or_none()
        if row:
            row.last_sent_at = _utc_now()
            await session.commit()

    @with_session
    async def delete_for_user(self, user_id: int, session: AsyncSession = None) -> None:
        """Remove verification rows after successful verify."""
        await session.execute(
            delete(VerificationCode).where(VerificationCode.user_id == user_id)
        )
        await session.commit()


verification_repository = VerificationRepository()
