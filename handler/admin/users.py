from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from model.enums import UserState
from repository import user_repository
from service import admin_panel_service
from utils import decorators, keyboard_utils


@Client.on_callback_query(filters.regex("^admin_users$"))
@decorators.check_admin
async def admin_users(bot: Client, query: CallbackQuery):
    await query.answer()
    await bot.reply(
        query,
        (
            "👥 **Users & ban**\n\n"
            "Ban or unban by verified school email.\n\n"
            "> Choose an action below."
        ),
        reply_markup=keyboard_utils.admin_users_menu(),
    )


@Client.on_callback_query(filters.regex("^admin_ban_prompt$"))
@decorators.check_admin
async def admin_ban_prompt(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.admin_ban_email)
    await query.answer()
    await bot.reply(
        query,
        (
            "🚫 **Ban user**\n\n"
            "Send the student's verified email in chat.\n\n"
            "> They cannot rejoin with the same email."
        ),
        reply_markup=keyboard_utils.admin_prompt_cancel(),
    )


@Client.on_callback_query(filters.regex("^admin_unban_prompt$"))
@decorators.check_admin
async def admin_unban_prompt(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.admin_unban_email)
    await query.answer()
    await bot.reply(
        query,
        (
            "✅ **Unban user**\n\n"
            "Send the email to restore access.\n\n"
            "> Must match a previously verified address."
        ),
        reply_markup=keyboard_utils.admin_prompt_cancel(),
    )
