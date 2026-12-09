from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from repository import user_repository
from utils import keyboard_utils


@Client.on_callback_query(filters.regex("^profile_view$"))
async def profile_view(bot: Client, query: CallbackQuery):
    user = await user_repository.get_user_by_user_id(query.from_user.id)
    if not user or not user.verified:
        return await query.answer("Verify first ✉️", show_alert=True)

    profile = await user_repository.get_profile_fields(query.from_user.id)
    text = (
        "👤 **My profile**\n\n"
        f"👤 Nickname: {profile.nickname or '—'}\n"
        f"🙋 Gender: {profile.gender or '—'}\n"
        f"📚 Year: {profile.grade or '—'}\n"
        f"🏛️ School: {profile.school or '—'}\n"
        f"✨ Interests: {profile.interests or '—'}\n\n"
        "> Tap a field below to edit."
    )
    await query.answer()
    await bot.reply(query, text, reply_markup=keyboard_utils.profile_menu())