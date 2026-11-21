from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from model.enums import UserState
from repository import user_repository


@Client.on_callback_query(filters.regex("^profile_edit$"))
async def profile_edit(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.editing_nickname)
    await query.answer()
    await bot.reply(
        query,
        "Send a new **nickname**.",
    )