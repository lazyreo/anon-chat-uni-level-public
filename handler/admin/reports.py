from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from repository import chat_repository
from utils import decorators


@Client.on_callback_query(filters.regex("^admin_reports$"))
@decorators.check_admin
async def admin_reports(bot: Client, query: CallbackQuery):
    reports = await chat_repository.list_reports(status="open")
    if not reports:
        text = "No open reports."
        kb = InlineKeyboardMarkup(
            [[InlineKeyboardButton("Back", callback_data="admin_menu")]]
        )
        await query.answer()
        return await bot.reply(query, text, reply_markup=kb)

    lines = []
    buttons = []
    for r in reports[:10]:
        lines.append(
            f"#{r.id} reporter {r.reporter_id} → {r.reported_id}: {r.reason[:80]}"
        )
        buttons.append(
            [
                InlineKeyboardButton(
                    f"Resolve #{r.id}", callback_data=f"admin_resolve_{r.id}"
                )
            ]
        )
    buttons.append([InlineKeyboardButton("Back", callback_data="admin_menu")])
    text = "**Open reports**\n\n" + "\n".join(lines)
    await query.answer()
    await bot.reply(query, text, reply_markup=InlineKeyboardMarkup(buttons))


@Client.on_callback_query(filters.regex(r"^admin_resolve_\d+$"))
@decorators.check_admin
async def admin_resolve_report(bot: Client, query: CallbackQuery):
    report_id = int(query.data.rsplit("_", 1)[1])
    ok = await chat_repository.resolve_report(report_id)
    await query.answer("Resolved." if ok else "Not found.", show_alert=not ok)
    await admin_reports(bot, query)