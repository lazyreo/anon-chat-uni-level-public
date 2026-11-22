from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from model.enums import UserState
from repository import user_repository
from utils import keyboard_utils


@Client.on_callback_query(filters.regex("^report_cancel$"))
async def report_cancel(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.none)
    await query.answer("Report cancelled.")
    await bot.reply(
        query,
        (
            "↩️ **Report cancelled**\n\n"
            "You are still in the chat.\n\n"
            "> Keep chatting — we're glad you stayed."
        ),
        reply_markup=keyboard_utils.chat_controls(),
    )