from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from model.enums import UserState
from repository import user_repository
from utils import keyboard_utils


@Client.on_callback_query(filters.regex("^profile_nick$"))
async def profile_nick(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.editing_nickname)
    await query.answer()
    await bot.reply(
        query,
        (
            "✏️ **Edit nickname**\n\n"
            "Send the new nickname in chat.\n\n"
            "> Shown to matches — keep it friendly."
        ),
        reply_markup=keyboard_utils.profile_menu(),
    )


@Client.on_callback_query(filters.regex("^profile_grade$"))
async def profile_grade(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.editing_grade)
    await query.answer()
    await bot.reply(
        query,
        (
            "📚 **Edit grade**\n\n"
            "Send your grade or year in chat."
        ),
        reply_markup=keyboard_utils.profile_menu(),
    )


@Client.on_callback_query(filters.regex("^profile_interests$"))
async def profile_interests(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.editing_interests)
    await query.answer()
    await bot.reply(
        query,
        (
            "✨ **Edit interests**\n\n"
            "Send interests separated by commas.\n\n"
            "> e.g. art, gaming, science"
        ),
        reply_markup=keyboard_utils.profile_menu(),
    )