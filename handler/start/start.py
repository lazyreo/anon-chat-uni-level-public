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
from utils import keyboard_utils


async def _render_start(bot: Client, message: Message | CallbackQuery, user_id: int):
    """Pick the right start screen for the user's progress."""
    user = await user_repository.get_user_by_user_id(user_id)
    if not user:
        text = (
            "Welcome to the school chat.\n\n"
            "> Verify with your school email to get started."
        )
        kb = keyboard_utils.cancel_to_start()
        await bot.reply(message, text, reply_markup=kb)
        return

    if user.banned:
        await bot.reply(
            message,
            (
                "Your account is not allowed to use this bot.\n\n"
                "> Contact your school admin if you think this is a mistake."
            ),
        )
        return

    if not user.verified:
        paused = await bot_settings_repository.registrations_paused()
        if paused:
            await bot.reply(
                message,
                (
                    "New signups are paused right now.\n\n"
                    "> Check back later or ask a school admin."
                ),
            )
            return
        await user_repository.set_state(user_id, UserState.awaiting_email)
        text = (
            "Welcome. This is an anonymous chat for students at your school.\n\n"
            "Send your **school email** (e.g. `you@yourschool.edu`).\n\n"
            "> Only approved school domains are accepted."
        )
        await bot.reply(
            message,
            text,
            reply_markup=keyboard_utils.cancel_to_start(),
        )
        return

    if await profile_service.needs_profile(user_id):
        await user_repository.set_state(user_id, UserState.editing_nickname)
        await bot.reply(
            message,
            (
                "Let's set up your short profile.\n\n"
                "Choose a **nickname** (shown to matches, not your real name)."
            ),
            reply_markup=keyboard_utils.cancel_to_start(),
        )
        return

    text = (
        "You're verified and ready.\n\n"
        f"Nickname: {user.nickname}\n"
        f"Grade: {user.grade}\n\n"
        "> Tap **Find a friend** to get matched with another student."
    )
    kb = keyboard_utils.main_menu()
    if await admin_panel_service.is_admin(user_id):
        rows = list(kb.inline_keyboard)
        rows.append(
            [InlineKeyboardButton("Admin panel", callback_data="admin_menu")]
        )
        kb = InlineKeyboardMarkup(rows)

    await bot.reply(message, text, reply_markup=kb)


@Client.on_message(filters.command("start") & filters.private & filters.incoming)
@Client.on_callback_query(filters.regex("^start$"))
async def start(bot: Client, message: Message | CallbackQuery):
    user_id = message.from_user.id if message.from_user else 0
    await _render_start(bot, message, user_id)