from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery, Message

from model.enums import UserState
from repository import bot_settings_repository, user_repository
from service import admin_panel_service
from utils import decorators, keyboard_utils


async def _render_admin(bot: Client, message: Message | CallbackQuery):
    """Show dashboard with stats and controls."""
    uid = message.from_user.id if message.from_user else 0
    await user_repository.set_state(uid, UserState.none)
    paused = await bot_settings_repository.registrations_paused()
    text = await admin_panel_service.dashboard_text()
    owner = admin_panel_service.is_owner(uid)
    await bot.reply(
        message,
        text,
        reply_markup=keyboard_utils.admin_dashboard(paused, owner=owner),
    )


@Client.on_message(filters.command("admin") & filters.private & filters.incoming)
@Client.on_callback_query(filters.regex("^admin_menu$"))
@Client.on_callback_query(filters.regex("^admin_refresh$"))
@decorators.check_admin
async def admin_panel(bot: Client, message: Message | CallbackQuery):
    await _render_admin(bot, message)


@Client.on_callback_query(filters.regex("^admin_reg_toggle$"))
@decorators.check_admin
async def admin_reg_toggle(bot: Client, query: CallbackQuery):
    paused = await admin_panel_service.toggle_registrations()
    label = "paused" if paused else "resumed"
    await query.answer(f"Registrations {label}")
    await _render_admin(bot, query)
