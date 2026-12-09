from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from model.enums import UserState
from repository import user_repository
from service import admin_panel_service
from utils import decorators, keyboard_utils


@Client.on_callback_query(filters.regex("^admin_domains$"))
@decorators.check_admin
@decorators.check_owner
async def admin_domains(bot: Client, query: CallbackQuery):
    text = await admin_panel_service.list_domains_text()
    await query.answer()
    await bot.reply(
        query,
        text,
        reply_markup=keyboard_utils.admin_domains_menu(),
    )


@Client.on_callback_query(filters.regex("^admin_domain_add$"))
@decorators.check_admin
@decorators.check_owner
async def admin_domain_add_prompt(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.admin_add_domain)
    await query.answer()
    await bot.reply(
        query,
        (
            "➕ **Add domain**\n\n"
            "Send the domain in chat, e.g. `school.edu`\n\n"
            "> Without the @ symbol."
        ),
        reply_markup=keyboard_utils.admin_prompt_cancel(),
    )


@Client.on_callback_query(filters.regex("^admin_domain_remove$"))
@decorators.check_admin
@decorators.check_owner
async def admin_domain_remove_prompt(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.admin_remove_domain)
    await query.answer()
    await bot.reply(
        query,
        (
            "➖ **Remove domain**\n\n"
            "Send the domain to remove from the allowlist."
        ),
        reply_markup=keyboard_utils.admin_prompt_cancel(),
    )
