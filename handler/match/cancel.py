from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from service import match_service
from utils import keyboard_utils


@Client.on_callback_query(filters.regex("^match_cancel$"))
async def match_cancel(bot: Client, query: CallbackQuery):
    await match_service.leave_queue(query.from_user.id)
    await query.answer("Search cancelled.")
    await bot.reply(
        query,
        "You left the match queue.",
        reply_markup=keyboard_utils.main_menu(),
    )