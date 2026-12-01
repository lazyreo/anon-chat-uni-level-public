from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from repository import user_repository
from service import account_service
from utils import keyboard_utils, ui_copy


@Client.on_callback_query(filters.regex("^account_logout$"))
async def account_logout_prompt(bot: Client, query: CallbackQuery):
    user = await user_repository.get_user_by_user_id(query.from_user.id)
    if not user or not user.verified:
        return await query.answer("Verify first ✉️", show_alert=True)

    await query.answer()
    await bot.reply(
        query,
        (
            "🚪 **Log out**\n\n"
            "You'll need to **verify your school email again** to use the bot.\n"
            "Your **nickname, grade, and interests** stay saved for your school email.\n"
            "Any active chat will end.\n\n"
            "> Continue?"
        ),
        reply_markup=keyboard_utils.logout_confirm(),
    )


@Client.on_callback_query(filters.regex("^logout_confirm$"))
async def logout_confirm(bot: Client, query: CallbackQuery):
    user = await user_repository.get_user_by_user_id(query.from_user.id)
    if not user or not user.verified:
        return await query.answer("Already logged out.", show_alert=True)

    partner_id = await account_service.logout(query.from_user.id)

    await query.answer("Logged out")
    await bot.reply(query, ui_copy.welcome_verify_text())

    if partner_id:
        await bot.send_message(
            partner_id,
            (
                "🚪 **Partner logged out**\n\n"
                "Your chat ended.\n\n"
                "> Tap **🔍 Find a friend** when you're ready."
            ),
            reply_markup=keyboard_utils.main_menu(),
        )