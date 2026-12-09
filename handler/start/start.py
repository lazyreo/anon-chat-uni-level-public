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
from service import account_service, admin_panel_service, profile_service, verification_service
from utils import keyboard_utils, ui_copy


async def _begin_email_signup(bot: Client, message: Message | CallbackQuery, user_id: int):
    paused = await bot_settings_repository.registrations_paused()
    if paused:
        await bot.reply(
            message,
            (
                "⏸️ **Signups paused**\n\n"
                "New registrations are closed.\n\n"
                "> Try again later."
            ),
        )
        return
    await user_repository.set_state(user_id, UserState.awaiting_email)
    await bot.reply(message, ui_copy.welcome_verify_text())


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
                "🚫 **Account restricted**\n\n"
                "You cannot use this bot.\n\n"
                "> Contact your school admin if this is wrong."
            ),
        )
        return

    if user.verified and user.email:
        if not await verification_service.is_allowed_school_email(user.email):
            await account_service.logout(user_id)
            await user_repository.set_state(user_id, UserState.awaiting_email)
            await bot.reply(message, ui_copy.domain_revoked_verify_text())
            return

    if not user.verified:
        await _begin_email_signup(bot, message, user_id)
        return

    if await profile_service.needs_profile(user_id):
        await profile_service.restart_onboarding(user_id)
        await bot.reply(message, ui_copy.verified_nickname_text())
        return

    profile = await user_repository.get_profile_fields(user_id)
    text = ui_copy.main_menu_text(
        profile.nickname or "—",
        profile.gender or "—",
        profile.grade or "—",
        profile.school or "—",
    )
    kb = keyboard_utils.main_menu()
    if await admin_panel_service.is_admin(user_id):
        rows = list(kb.inline_keyboard)
        rows.append([InlineKeyboardButton("🛠 Admin", callback_data="admin_menu")])
        kb = InlineKeyboardMarkup(rows)

    await bot.reply(message, text, reply_markup=kb)


@Client.on_message(filters.command("start") & filters.private & filters.incoming)
@Client.on_callback_query(filters.regex("^start$"))
async def start(bot: Client, message: Message | CallbackQuery):
    user_id = message.from_user.id if message.from_user else 0
    await user_repository.set_state(user_id, UserState.none)
    await _render_start(bot, message, user_id)