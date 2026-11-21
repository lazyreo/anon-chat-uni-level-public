from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from repository import user_repository
from service import match_service
from utils import keyboard_utils


@Client.on_callback_query(filters.regex("^match_find$"))
async def match_find(bot: Client, query: CallbackQuery):
    user_id = query.from_user.id
    user = await user_repository.get_user_by_user_id(user_id)
    if not user or not user.verified:
        return await query.answer("Verify your email first.", show_alert=True)

    if not user.nickname or not user.grade or not user.interests:
        return await query.answer("Complete your profile first.", show_alert=True)

    matched, chat_id, partner = await match_service.join_queue(user_id)

    if matched and partner:
        intro_self = match_service.match_intro_text(partner)
        me = await user_repository.get_user_by_user_id(user_id)
        intro_partner = match_service.match_intro_text(me)
        await bot.send_message(
            user_id,
            intro_self,
            reply_markup=keyboard_utils.chat_controls(),
        )
        await bot.send_message(
            partner.id,
            intro_partner,
            reply_markup=keyboard_utils.chat_controls(),
        )
        await query.answer("Matched!")
        await bot.reply(
            query,
            "You are in a chat. Send a message to talk.",
            reply_markup=keyboard_utils.chat_controls(),
        )
        return

    if matched and chat_id:
        await query.answer("Already in a chat.")
        return

    await query.answer("Waiting for someone…")
    await bot.reply(
        query,
        (
            "Looking for a classmate…\n\n"
            "> Stay on this chat. You will be notified when someone joins."
        ),
        reply_markup=keyboard_utils.queue_cancel(),
    )