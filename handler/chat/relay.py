from pyrogram import StopPropagation, filters
from pyrogram.client import Client
from pyrogram.types import Message

from model.enums import UserState
from repository import user_repository
from service import chat_relay_service


@Client.on_message(filters.private & filters.incoming, group=1)
async def relay_chat_message(bot: Client, message: Message):
    """Relay supported message types while user has an active chat."""
    if not message.from_user:
        return

    user = await user_repository.get_user_by_user_id(message.from_user.id)
    if not user or user.banned:
        return

    if user.state and user.state != UserState.none.value:
        return

    if message.text and message.text.startswith("/"):
        return

    partner_id = await chat_relay_service.partner_for_relay(message.from_user.id)
    if not partner_id:
        return

    await chat_relay_service.relay_message(bot, message, partner_id)
    raise StopPropagation
