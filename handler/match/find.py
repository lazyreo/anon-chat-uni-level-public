from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from repository import user_repository
from service import match_service
from utils import keyboard_utils, ui_copy


@Client.on_callback_query(filters.regex("^match_find$"))
async def match_find(bot: Client, query: CallbackQuery):
    user_id = query.from_user.id
    user = await user_repository.get_user_by_user_id(user_id)
    if not user or not user.verified:
        return await query.answer("Verify your email first ✉️", show_alert=True)

    if not user.nickname or not user.grade or not user.interests:
        return await query.answer("Complete your profile first 👤", show_alert=True)

    matched, chat_id, partner = await match_service.join_queue(user_id)

    if matched and partner:
        me = await user_repository.get_user_by_user_id(user_id)
        intro_self = match_service.match_intro_text(partner)
        intro_partner = match_service.match_intro_text(me)
        await bot.reply(query, intro_self, reply_markup=keyboard_utils.chat_controls())
        await bot.send_message(
            partner.id,
            intro_partner,
            reply_markup=keyboard_utils.chat_controls(),
        )
        await query.answer("Matched ✨")
        return

    if matched and chat_id:
        await query.answer("Already in chat 💬")
        await bot.reply(
            query,
            (
                "💬 **In chat**\n\n"
                "Send a message to talk.\n\n"
                "> Controls are on the match message above."
            ),
            reply_markup=keyboard_utils.chat_controls(),
        )
        return

    await query.answer()
    await bot.reply(
        query,
        ui_copy.searching_text(),
        reply_markup=keyboard_utils.queue_searching(),
    )