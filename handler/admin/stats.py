from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from service import admin_panel_service
from utils import decorators


@Client.on_callback_query(filters.regex("^admin_stats$"))
@decorators.check_admin
async def admin_stats(bot: Client, query: CallbackQuery):
    text = await admin_panel_service.stats_text()
    kb = InlineKeyboardMarkup(
        [[InlineKeyboardButton("Back", callback_data="admin_menu")]]
    )
    await query.answer()
    await bot.reply(query, text, reply_markup=kb)