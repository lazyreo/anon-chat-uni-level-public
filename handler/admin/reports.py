from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from repository import chat_repository, user_repository
from utils import decorators, keyboard_utils

_PAGE_SIZE = 3


def _reports_keyboard(reports, page: int, total: int) -> InlineKeyboardMarkup:
    """Build paginated report actions (max two buttons per row)."""
    buttons = []
    for r in reports:
        buttons.append(
            [
                InlineKeyboardButton(
                    f"Resolve #{r.id}", callback_data=f"admin_resolve_{r.id}:{page}"
                ),
                InlineKeyboardButton(
                    f"Ban #{r.id}", callback_data=f"admin_ban_report_{r.id}:{page}"
                ),
            ]
        )
    nav = []
    if page > 0:
        nav.append(
            InlineKeyboardButton("Prev", callback_data=f"admin_reports:{page - 1}")
        )
    if (page + 1) * _PAGE_SIZE < total:
        nav.append(
            InlineKeyboardButton("Next", callback_data=f"admin_reports:{page + 1}")
        )
    if nav:
        buttons.append(nav)
    buttons.append([InlineKeyboardButton("Back", callback_data="admin_menu")])
    return InlineKeyboardMarkup(buttons)


async def _show_reports(bot: Client, query: CallbackQuery, page: int):
    all_open = await chat_repository.list_reports(status="open")
    total = len(all_open)
    chunk = all_open[page * _PAGE_SIZE : (page + 1) * _PAGE_SIZE]

    if not total:
        await bot.reply(
            query,
            "**Reports**\n\nNo open reports.",
            reply_markup=keyboard_utils.admin_back(),
        )
        return

    lines = [
        f"#{r.id} · {r.reason[:60]}{'…' if len(r.reason) > 60 else ''}" for r in chunk
    ]
    text = (
        f"**Reports** (page {page + 1})\n\n"
        + "\n".join(lines)
        + f"\n\nOpen total: {total}"
    )
    await bot.reply(
        query,
        text,
        reply_markup=_reports_keyboard(chunk, page, total),
    )


@Client.on_callback_query(filters.regex(r"^admin_reports:\d+$"))
@decorators.check_admin
async def admin_reports(bot: Client, query: CallbackQuery):
    page = int(query.data.rsplit(":", 1)[1])
    await query.answer()
    await _show_reports(bot, query, page)


@Client.on_callback_query(filters.regex(r"^admin_resolve_\d+:\d+$"))
@decorators.check_admin
async def admin_resolve_report(bot: Client, query: CallbackQuery):
    body = query.data.replace("admin_resolve_", "")
    report_id_str, page_str = body.split(":", 1)
    report_id = int(report_id_str)
    page = int(page_str)
    ok = await chat_repository.resolve_report(report_id)
    await query.answer("Resolved." if ok else "Not found.", show_alert=not ok)
    await _show_reports(bot, query, page)


@Client.on_callback_query(filters.regex(r"^admin_ban_report_\d+:\d+$"))
@decorators.check_admin
async def admin_ban_from_report(bot: Client, query: CallbackQuery):
    body = query.data.replace("admin_ban_report_", "")
    report_id_str, page_str = body.split(":", 1)
    report_id = int(report_id_str)
    page = int(page_str)
    reports = await chat_repository.list_reports(status="open")
    target = next((r for r in reports if r.id == report_id), None)
    if not target:
        await query.answer("Report not found.", show_alert=True)
        return
    await user_repository.ban_user(target.reported_id)
    await chat_repository.resolve_report(report_id)
    await query.answer("User banned.")
    await _show_reports(bot, query, page)
