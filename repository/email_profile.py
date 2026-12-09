from typing import NamedTuple

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import with_session
from model import EmailProfile, User


class ProfileFields(NamedTuple):
    nickname: str | None
    gender: str | None
    grade: str | None
    school: str | None
    interests: str | None

    def complete(self) -> bool:
        return bool(
            self.nickname
            and self.gender
            and self.grade
            and self.school
            and self.interests
        )


class EmailProfileRepository:
    @with_session
    async def get_by_email(
        self, email: str, session: AsyncSession = None
    ) -> EmailProfile | None:
        result = await session.execute(
            select(EmailProfile).where(EmailProfile.email == email.lower())
        )
        return result.scalar_one_or_none()

    @with_session
    async def ensure_exists(self, email: str, session: AsyncSession = None) -> None:
        stmt = (
            pg_insert(EmailProfile)
            .values(email=email.lower())
            .on_conflict_do_nothing(index_elements=["email"])
        )
        await session.execute(stmt)
        await session.commit()

    @with_session
    async def update_fields(
        self,
        email: str,
        *,
        nickname: str | None = None,
        gender: str | None = None,
        grade: str | None = None,
        school: str | None = None,
        interests: str | None = None,
        session: AsyncSession = None,
    ) -> None:
        email = email.lower()
        stmt = (
            pg_insert(EmailProfile)
            .values(email=email)
            .on_conflict_do_nothing(index_elements=["email"])
        )
        await session.execute(stmt)
        values: dict = {}
        if nickname is not None:
            values["nickname"] = nickname[:64]
        if gender is not None:
            values["gender"] = gender[:32]
        if grade is not None:
            values["grade"] = grade[:32]
        if school is not None:
            values["school"] = school[:32]
        if interests is not None:
            values["interests"] = interests
        if not values:
            await session.commit()
            return
        result = await session.execute(
            select(EmailProfile).where(EmailProfile.email == email)
        )
        row = result.scalar_one()
        for key, val in values.items():
            setattr(row, key, val)
        await session.commit()

    @with_session
    async def reset_fields(self, email: str, session: AsyncSession = None) -> None:
        """Clear all match profile fields (re-onboarding)."""
        result = await session.execute(
            select(EmailProfile).where(EmailProfile.email == email.lower())
        )
        row = result.scalar_one_or_none()
        if not row:
            await self.ensure_exists(email, session=session)
            return
        row.nickname = None
        row.gender = None
        row.grade = None
        row.school = None
        row.interests = None
        await session.commit()

    @with_session
    async def fields_for_user(
        self, user_id: int, session: AsyncSession = None
    ) -> ProfileFields:
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user or not user.email:
            return ProfileFields(None, None, None, None, None)
        ep_result = await session.execute(
            select(EmailProfile).where(EmailProfile.email == user.email.lower())
        )
        profile = ep_result.scalar_one_or_none()
        if not profile:
            return ProfileFields(None, None, None, None, None)
        return ProfileFields(
            profile.nickname,
            profile.gender,
            profile.grade,
            profile.school,
            profile.interests,
        )

    @with_session
    async def profile_complete_for_user(
        self, user_id: int, session: AsyncSession = None
    ) -> bool:
        fields = await self.fields_for_user(user_id, session=session)
        return fields.complete()


email_profile_repository = EmailProfileRepository()