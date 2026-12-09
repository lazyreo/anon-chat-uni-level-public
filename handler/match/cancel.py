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
    profile = await user_repository.get_profile_fields(query.from_user.id)
    await bot.reply(
        query,
        ui_copy.main_menu_text(
            profile.nickname or "—",
            profile.gender or "—",
            profile.grade or "—",
            profile.school or "—",
        ),
        reply_markup=keyboard_utils.main_menu(),
    )
