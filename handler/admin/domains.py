from pyrogram import StopPropagation, filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from repository import school_domain_repository
from service import admin_panel_service
from utils import decorators, email_utils

_ADMIN_DOMAIN_ADD = "admin_domain_add"
_ADMIN_DOMAIN_REMOVE = "admin_domain_remove"


@Client.on_callback_query(filters.regex("^admin_domains$"))
@decorators.check_admin
async def admin_domains(bot: Client, query: CallbackQuery):
    text = await admin_panel_service.list_domains_text()
    kb = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Add domain", callback_data=_ADMIN_DOMAIN_ADD),
                InlineKeyboardButton("Remove domain", callback_data=_ADMIN_DOMAIN_REMOVE),
            ],
            [InlineKeyboardButton("Back", callback_data="admin_menu")],
        ]
    )
    await query.answer()
    await bot.reply(query, text, reply_markup=kb)


@Client.on_callback_query(filters.regex(f"^{_ADMIN_DOMAIN_ADD}$"))
@decorators.check_admin
async def admin_domain_add_prompt(bot: Client, query: CallbackQuery):
    await query.answer()
    await bot.send_message(
        query.from_user.id,
        "Send the domain to allow (e.g. `school.edu`).",
    )
    # ponytail: admin domain add uses next text message with prefix
    await bot.send_message(
        query.from_user.id,
        "Prefix your message with `add:` e.g. add:school.edu",
    )


@Client.on_callback_query(filters.regex(f"^{_ADMIN_DOMAIN_REMOVE}$"))
@decorators.check_admin
async def admin_domain_remove_prompt(bot: Client, query: CallbackQuery):
    await query.answer()
    await bot.send_message(
        query.from_user.id,
        "Prefix your message with `remove:` e.g. remove:school.edu",
    )


@Client.on_message(filters.private & filters.text & filters.regex(r"^(add|remove):"), group=-2)
async def admin_domain_text(bot: Client, message: Message):
    if not await admin_panel_service.is_admin(message.from_user.id):
        return

    action, _, rest = message.text.partition(":")
    domain = email_utils.normalize(rest).replace("@", "")
    if not domain or " " in domain:
        await message.reply("Invalid domain.")
        raise StopPropagation

    if action == "add":
        try:
            await school_domain_repository.add_domain(domain)
            await message.reply(f"Added `{domain}`.")
        except Exception:
            await message.reply("Domain already exists or could not be saved.")
    else:
        removed = await school_domain_repository.remove_domain(domain)
        await message.reply(
            f"Removed `{domain}`." if removed else "Domain not found."
        )
    raise StopPropagation