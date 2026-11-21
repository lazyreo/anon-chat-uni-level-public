from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from model.enums import UserState
from repository import bot_settings_repository, user_repository
from service import admin_panel_service, profile_service
from utils import keyboard_utils, ui_copy


async def _render_start(bot: Client, message: Message | CallbackQuery, user_id: int):
    """Pick the right start screen for the user's progress."""
    user = await user_repository.get_user_by_user_id(user_id)
    if not user:
        await user_repository.add_user(user_id)
        user = await user_repository.get_user_by_user_id(user_id)

    if user.banned:
        await bot.reply(
            message,
            (
                "**Account restricted**\n\n"
                "You cannot use this bot.\n\n"
                "> Contact your school admin if this is wrong."
            ),
        )
        return

    if not user.verified:
        paused = await bot_settings_repository.registrations_paused()
        if paused:
            await bot.reply(
                message,
                (
                    "**Signups paused**\n\n"
                    "New registrations are closed.\n\n"
                    "> Try again later."
                ),
            )
            return
        await user_repository.set_state(user_id, UserState.awaiting_email)
        text = (
            "**Verify email**\n\n"
            "Send your school email in chat.\n"
            "Example: `you@yourschool.edu`\n\n"
            "> Only approved school domains work."
        )
        await bot.reply(message, text, reply_markup=keyboard_utils.verify_email())
        return

    if await profile_service.needs_profile(user_id):
        await user_repository.set_state(user_id, UserState.editing_nickname)
        await bot.reply(
            message,
            (
                "**Your profile**\n\n"
                "Send a **nickname** for matches.\n\n"
                "> Not your legal name."
            ),
            reply_markup=keyboard_utils.profile_setup_cancel(),
        )
        return

    text = ui_copy.main_menu_text(user.nickname or "—", user.grade or "—")
    kb = keyboard_utils.main_menu()
    if await admin_panel_service.is_admin(user_id):
        rows = list(kb.inline_keyboard)
        rows.append([InlineKeyboardButton("Admin", callback_data="admin_menu")])
        kb = InlineKeyboardMarkup(rows)

    await bot.reply(message, text, reply_markup=kb)


@Client.on_message(filters.command("start") & filters.private & filters.incoming)
@Client.on_callback_query(filters.regex("^start$"))
async def start(bot: Client, message: Message | CallbackQuery):
    user_id = message.from_user.id if message.from_user else 0
    await user_repository.set_state(user_id, UserState.none)
    await _render_start(bot, message, user_id)
