#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File: on_startup.py
Author: Maria Kevin
Description: Bot startup hook.
"""

import pyrogram as pg
from loguru import logger

from app import Context, configs, init_db
from repository import admin_repository
from service import add_admin, add_user, log_service, set_commands


@pg.client.Client.on_start()
async def on_start(client: pg.client.Client, *args, **kwargs):
    logger.info("Starting bot...")
    await init_db()
    await add_admin(configs.OWNER_ID)

    for admin_id in configs.admin_id_list:
        if admin_id != configs.OWNER_ID:
            existing = await admin_repository.get_admin_by_user_id(admin_id)
            if not existing:
                await admin_repository.add_admin(admin_id)

    try:
        client.owner = await client.get_users(configs.OWNER_ID)  # type: ignore
        await add_user(client.owner)
    except Exception as e:
        logger.error(f"Make sure the owner start the bot first: {e}")

    await set_commands(app=client)

    logger.info(f"Bot started as {client.me.first_name} (ID: {client.me.id})")

    Context.bot = client
    await log_service.ensure_topics_exist(client)
