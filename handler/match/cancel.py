from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from repository import user_repository
from service import match_service
from utils import keyboard_utils, ui_copy


@Client.on_callback_query(filters.regex("^match_cancel$"))
async def match_cancel(bot: Client, query: CallbackQuery):
    await match_service.leave_queue(query.from_user.id)
    await query.answer("Search cancelled")
    user = await user_repository.get_user_by_user_id(query.from_user.id)
    grade = user.grade if user else "—"
    nick = user.nickname if user else "—"
    await bot.reply(
        query,
        ui_copy.main_menu_text(nick or "—", grade or "—"),
        reply_markup=keyboard_utils.main_menu(),
    )
