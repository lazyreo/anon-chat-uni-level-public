from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery, Message

from repository import bot_settings_repository
from service import admin_panel_service
from utils import decorators, keyboard_utils


@Client.on_message(filters.command("admin") & filters.private & filters.incoming)
@Client.on_callback_query(filters.regex("^admin_menu$"))
@decorators.check_admin
async def admin_panel(bot: Client, message: Message | CallbackQuery):
    paused = await bot_settings_repository.registrations_paused()
    text = (
        "**Admin panel**\n\n"
        "> Manage reports, bans, school domains, and registrations."
    )
    await bot.reply(
        message,
        text,
        reply_markup=keyboard_utils.admin_menu(paused),
    )


@Client.on_callback_query(filters.regex("^admin_reg_toggle$"))
@decorators.check_admin
async def admin_reg_toggle(bot: Client, query: CallbackQuery):
    paused = await admin_panel_service.toggle_registrations()
    label = "paused" if paused else "resumed"
    await query.answer(f"Registrations {label}")
    await admin_panel(bot, query)