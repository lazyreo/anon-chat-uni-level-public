from pyrogram import StopPropagation, filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery, Message

from repository import user_repository
from service import admin_panel_service
from utils import decorators, email_utils


@Client.on_callback_query(filters.regex("^admin_ban_email$"))
@decorators.check_admin
async def admin_ban_email_prompt(bot: Client, query: CallbackQuery):
    await query.answer()
    await bot.send_message(
        query.from_user.id,
        "Ban by verified email: send `ban:student@school.edu`",
    )


@Client.on_callback_query(filters.regex("^admin_unban_email$"))
@decorators.check_admin
async def admin_unban_email_prompt(bot: Client, query: CallbackQuery):
    await query.answer()
    await bot.send_message(
        query.from_user.id,
        "Unban by email: send `unban:student@school.edu`",
    )


@Client.on_message(filters.private & filters.text & filters.regex(r"^(ban|unban):"), group=-2)
async def admin_ban_text(bot: Client, message: Message):
    if not await admin_panel_service.is_admin(message.from_user.id):
        return

    action, _, rest = message.text.partition(":")
    email = email_utils.normalize(rest)
    if not email_utils.is_valid_format(email):
        await message.reply("Invalid email.")
        raise StopPropagation

    if action == "ban":
        ok = await user_repository.ban_by_email(email)
        await message.reply(
            f"Banned `{email}`." if ok else "No verified user with that email."
        )
    else:
        ok = await user_repository.unban_by_email(email)
        await message.reply(
            f"Unbanned `{email}`." if ok else "No user found with that email."
        )
    raise StopPropagation