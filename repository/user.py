#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File: user.py
Author: Maria Kevin
Created: 2025-12-13
Description: Brief description
"""

__author__ = "Maria Kevin"
__version__ = "0.1.0"


from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from model import User
from app.database import with_session


class UserRepository:
    @with_session
    async def get_user_by_user_id(self, user_id: int, session: AsyncSession = None):
        result = await session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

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
    async def ban_user(self, user_id: int, session: AsyncSession = None):
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if user:
            user.banned = True
            await session.commit()

    @with_session
    async def unban_user(self, user_id: int, session: AsyncSession = None):
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if user:
            user.banned = False
            await session.commit()


user_repository = UserRepository()
