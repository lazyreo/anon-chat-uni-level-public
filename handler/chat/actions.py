from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from model.enums import UserState
from repository import chat_repository, user_repository
from service import chat_relay_service, match_service
from utils import keyboard_utils


@Client.on_callback_query(filters.regex("^chat_stop$"))
async def chat_stop(bot: Client, query: CallbackQuery):
    user_id = query.from_user.id
    chat_id, partner_id = await match_service.end_chat_for_user(user_id)
    if not chat_id:
        return await query.answer("No active chat.", show_alert=True)

    await query.answer("Chat ended.")
    await bot.reply(
        query,
        "Chat ended. Tap **Find a friend** when you want a new match.",
        reply_markup=keyboard_utils.main_menu(),
    )
    if partner_id:
        await bot.send_message(
            partner_id,
            "Your partner ended the chat.",
            reply_markup=keyboard_utils.main_menu(),
        )


@Client.on_callback_query(filters.regex("^chat_next$"))
async def chat_next(bot: Client, query: CallbackQuery):
    user_id = query.from_user.id
    chat_id, ended_partner = await match_service.end_chat_for_user(user_id)
    if not chat_id:
        return await query.answer("No active chat.", show_alert=True)

    if ended_partner:
        await bot.send_message(
            ended_partner,
            "Your partner skipped to someone new.",
            reply_markup=keyboard_utils.main_menu(),
        )

    matched, new_chat_id, partner = await match_service.join_queue(user_id)
    if matched and partner:
        me = await user_repository.get_user_by_user_id(user_id)
        await bot.send_message(
            user_id,
            match_service.match_intro_text(partner),
            reply_markup=keyboard_utils.chat_controls(),
        )
        await bot.send_message(
            partner.id,
            match_service.match_intro_text(me),
            reply_markup=keyboard_utils.chat_controls(),
        )
        await query.answer("New match!")
    else:
        await query.answer("Searching…")
        await bot.reply(
            query,
            "Finding your next match…",
            reply_markup=keyboard_utils.queue_cancel(),
        )


@Client.on_callback_query(filters.regex("^chat_block$"))
async def chat_block(bot: Client, query: CallbackQuery):
    user_id = query.from_user.id
    partner_id = await match_service.partner_id(user_id)
    if not partner_id:
        return await query.answer("No active chat.", show_alert=True)

    await chat_repository.add_block(user_id, partner_id)
    await match_service.end_chat_for_user(user_id)
    await match_service.end_chat_for_user(partner_id)
    await query.answer("User blocked.")
    await bot.reply(
        query,
        "Blocked. You will not be matched with this person again.",
        reply_markup=keyboard_utils.main_menu(),
    )
    await bot.send_message(
        partner_id,
        "Your partner left and blocked further contact.",
        reply_markup=keyboard_utils.main_menu(),
    )


@Client.on_callback_query(filters.regex("^chat_report$"))
async def chat_report(bot: Client, query: CallbackQuery):
    partner_id = await match_service.partner_id(query.from_user.id)
    if not partner_id:
        return await query.answer("No active chat.", show_alert=True)

    await user_repository.set_state(query.from_user.id, UserState.reporting)
    await query.answer()
    await bot.reply(
        query,
        (
            "Send a short **reason** for this report.\n\n"
            "> Admins only see your account and chat metadata."
        ),
        reply_markup=keyboard_utils.chat_controls(),
    )


@Client.on_callback_query(filters.regex("^chat_share_contact$"))
async def chat_share_contact(bot: Client, query: CallbackQuery):
    user_id = query.from_user.id
    user = await user_repository.get_user_by_user_id(user_id)
    if not user or not user.active_chat_id:
        return await query.answer("No active chat.", show_alert=True)

    ready, a_id, b_id = await chat_relay_service.try_share_contacts(
        user.active_chat_id, user_id
    )
    if not ready:
        await query.answer(
            "Waiting for your partner to tap Share contact too.",
            show_alert=True,
        )
        return

    await query.answer("Contacts shared!")
    if a_id and b_id:
        tg_a = await bot.get_users(a_id)
        tg_b = await bot.get_users(b_id)
        un_a = f"@{tg_a.username}" if tg_a.username else f"User {a_id}"
        un_b = f"@{tg_b.username}" if tg_b.username else f"User {b_id}"
        await bot.send_message(
            a_id,
            (
                "You both agreed to share contact.\n\n"
                f"Partner: {un_b}"
            ),
            reply_markup=keyboard_utils.chat_controls(),
        )
        await bot.send_message(
            b_id,
            (
                "You both agreed to share contact.\n\n"
                f"Partner: {un_a}"
            ),
            reply_markup=keyboard_utils.chat_controls(),
        )