#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File: admin.py
Author: Maria Kevin
Created: 2025-12-13
Description: Brief description
"""

__author__ = "Maria Kevin"
__version__ = "0.1.0"


from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from model import Admin
from app.database import with_session


class AdminRepository:
    @with_session
    async def get_admin_by_user_id(self, user_id: int, session: AsyncSession = None):
        result = await session.execute(select(Admin).where(Admin.id == user_id))
        return result.scalar_one_or_none()

    @with_session
    async def add_admin(self, user_id: int, session: AsyncSession = None):
        admin = Admin(id=user_id)
        session.add(admin)
        await session.commit()
        return admin

    @with_session
    async def remove_admin(self, user_id: int, session: AsyncSession = None):
        result = await session.execute(select(Admin).where(Admin.id == user_id))
        admin = result.scalar_one_or_none()
        if admin:
            await session.delete(admin)
            await session.commit()

    @with_session
    async def get_admins(self, session: AsyncSession = None):
        result = await session.execute(select(Admin))
        return list(result.scalars().all())


admin_repository = AdminRepository()
