#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File: user.py
Author: Maria Kevin
Created: 2025-12-13
Description: User persistence.
"""

__author__ = "Maria Kevin"
__version__ = "0.1.0"


from typing import Optional

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import with_session
from model import User
from model.enums import UserState


class UserRepository:
    @with_session
    async def get_user_by_user_id(self, user_id: int, session: AsyncSession = None):
        result = await session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    @with_session
    async def get_user_by_email(self, email: str, session: AsyncSession = None):
        result = await session.execute(select(User).where(User.email == email.lower()))
        return result.scalar_one_or_none()

    @with_session
    async def ensure_user(self, user_id: int, session: AsyncSession = None) -> User:
        """Insert a minimal users row if missing (required before admins FK)."""
        stmt = (
            pg_insert(User)
            .values(id=user_id)
            .on_conflict_do_nothing(index_elements=["id"])
        )
        await session.execute(stmt)
        await session.commit()
        result = await session.execute(select(User).where(User.id == user_id))
        return result.scalar_one()

    @with_session
    async def add_user(self, user_id: int, session: AsyncSession = None):
        user = User(id=user_id)
        session.add(user)
        await session.commit()

    @with_session
    async def remove_user(self, user_id: int, session: AsyncSession = None):
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if user:
            await session.delete(user)
            await session.commit()

    @with_session
    async def get_users(
        self, skip: int = 0, limit: Optional[int] = None, session: AsyncSession = None
    ):
        stmt = select(User).offset(skip)
        if limit:
            stmt = stmt.limit(limit)
        result = await session.execute(stmt)
        return list(result.scalars().all())

    @with_session
    async def get_users_count(self, session: AsyncSession = None):
        result = await session.execute(select(func.count()).select_from(User))
        return result.scalar()

    @with_session
    async def count_verified(self, session: AsyncSession = None) -> int:
        result = await session.execute(
            select(func.count()).select_from(User).where(User.verified.is_(True))
        )
        return result.scalar() or 0

    @with_session
    async def ban_user(self, user_id: int, session: AsyncSession = None):
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if user:
            user.banned = True
            await session.commit()

    @with_session
    async def ban_by_email(self, email: str, session: AsyncSession = None) -> bool:
        result = await session.execute(select(User).where(User.email == email.lower()))
        user = result.scalar_one_or_none()
        if user:
            user.banned = True
            await session.commit()
            return True
        return False

    @with_session
    async def unban_user(self, user_id: int, session: AsyncSession = None):
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if user:
            user.banned = False
            await session.commit()

    @with_session
    async def unban_by_email(self, email: str, session: AsyncSession = None) -> bool:
        result = await session.execute(select(User).where(User.email == email.lower()))
        user = result.scalar_one_or_none()
        if user:
            user.banned = False
            await session.commit()
            return True
        return False

    @with_session
    async def set_state(
        self, user_id: int, state: UserState, session: AsyncSession = None
    ) -> None:
        await session.execute(
            update(User).where(User.id == user_id).values(state=state.value)
        )
        await session.commit()

    @with_session
    async def clear_account_session(
        self, user_id: int, session: AsyncSession = None
    ) -> None:
        """Log out: unlink email; profile stays on the school email record."""
        await session.execute(
            update(User)
            .where(User.id == user_id)
            .values(
                email=None,
                verified=False,
                state=UserState.awaiting_email.value,
                in_match_queue=False,
                active_chat_id=None,
                share_contact_ready=False,
            )
        )
        await session.commit()

    @with_session
    async def mark_verified(
        self, user_id: int, email: str, session: AsyncSession = None
    ) -> None:
        from repository.email_profile import email_profile_repository

        normalized = email.lower()
        await session.execute(
            update(User)
            .where(User.id == user_id)
            .values(
                email=normalized,
                verified=True,
                state=UserState.none.value,
            )
        )
        await session.commit()
        await email_profile_repository.ensure_exists(normalized)

    @with_session
    async def update_profile(
        self,
        user_id: int,
        nickname: str | None = None,
        gender: str | None = None,
        grade: str | None = None,
        school: str | None = None,
        interests: str | None = None,
        session: AsyncSession = None,
    ) -> None:
        from repository.email_profile import email_profile_repository

        user = await self.get_user_by_user_id(user_id, session=session)
        if not user or not user.email:
            return
        await email_profile_repository.update_fields(
            user.email,
            nickname=nickname,
            gender=gender,
            grade=grade,
            school=school,
            interests=interests,
        )

    @with_session
    async def profile_complete(
        self, user_id: int, session: AsyncSession = None
    ) -> bool:
        from repository.email_profile import email_profile_repository

        return await email_profile_repository.profile_complete_for_user(
            user_id, session=session
        )

    @with_session
    async def get_profile_fields(self, user_id: int, session: AsyncSession = None):
        from repository.email_profile import email_profile_repository

        return await email_profile_repository.fields_for_user(user_id, session=session)

    @with_session
    async def set_queue(
        self, user_id: int, in_queue: bool, session: AsyncSession = None
    ) -> None:
        await session.execute(
            update(User).where(User.id == user_id).values(in_match_queue=in_queue)
        )
        await session.commit()

    @with_session
    async def set_active_chat(
        self,
        user_id: int,
        chat_id: int | None,
        session: AsyncSession = None,
    ) -> None:
        await session.execute(
            update(User)
            .where(User.id == user_id)
            .values(
                active_chat_id=chat_id,
                share_contact_ready=False,
                in_match_queue=False,
            )
        )
        await session.commit()

    @with_session
    async def find_queue_partner(
        self, user_id: int, session: AsyncSession = None
    ) -> User | None:
        """Find another user waiting in queue, excluding blocks and bans."""
        from repository import chat_repository

        result = await session.execute(
            select(User)
            .where(
                User.in_match_queue.is_(True),
                User.id != user_id,
                User.verified.is_(True),
                User.banned.is_(False),
                User.active_chat_id.is_(None),
            )
            .order_by(User.id)
            .limit(20)
        )
        candidates = list(result.scalars().all())
        for candidate in candidates:
            if await chat_repository.are_blocked(
                user_id, candidate.id, session=session
            ):
                continue
            return candidate
        return None

    @with_session
    async def list_in_queue(self, session: AsyncSession = None) -> list[User]:
        result = await session.execute(
            select(User).where(User.in_match_queue.is_(True))
        )
        return list(result.scalars().all())


user_repository = UserRepository()
