import functools

from pyrogram.client import Client
from pyrogram.types import CallbackQuery, Message

from service import admin_panel_service


def check_admin(func):
    """Allow OWNER_ID, ADMIN_IDS, or DB admin."""

    @functools.wraps(func)
    async def wrapper(client: Client, message: Message | CallbackQuery):
        user = getattr(message, "from_user", None)
        chat_id = user.id if user else None

        if not chat_id or not await admin_panel_service.is_admin(chat_id):
            return await client.reply(
                message, "You are not allowed to use this command."
            )
        return await func(client, message)

    return wrapper
