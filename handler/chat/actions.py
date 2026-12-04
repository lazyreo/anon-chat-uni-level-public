from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery, Message

from model.enums import UserState
from repository import chat_repository, user_repository
from service import chat_relay_service, match_service
from utils import keyboard_utils, ui_copy

_PARTNER_LEFT_TEXT = (
    "👋 **Partner left**\n\n"
    "Your chat ended.\n\n"
    "> Tap **🔍 Find a friend** to match again."
)


async def _end_user_chat(
    bot: Client, user_id: int, reply_target: Message | CallbackQuery
) -> int | None:
    """End active chat. Returns partner_id, or None if there was no chat."""
    chat_id, partner_id = await match_service.end_chat_for_user(user_id)
    if not chat_id:
        return None

    await bot.reply(
        reply_target,
        ui_copy.chat_ended_text(),
        reply_markup=keyboard_utils.main_menu(),
    )
    if partner_id:
        await bot.send_message(
            partner_id,
            _PARTNER_LEFT_TEXT,
            reply_markup=keyboard_utils.main_menu(),
        )
    return partner_id


@Client.on_message(filters.command("stop") & filters.private & filters.incoming)
async def stop_chat_command(bot: Client, message: Message):
    partner_id = await _end_user_chat(bot, message.from_user.id, message)
    if partner_id is None:
        await message.reply(
            "No active chat.",
            reply_markup=keyboard_utils.main_menu(),
        )


@Client.on_callback_query(filters.regex("^chat_stop$"))
async def chat_stop(bot: Client, query: CallbackQuery):
    partner_id = await _end_user_chat(bot, query.from_user.id, query)
    if partner_id is None:
        return await query.answer("No active chat.", show_alert=True)

    await query.answer("Chat ended 👋")


@Client.on_callback_query(filters.regex("^chat_next$"))
async def chat_next(bot: Client, query: CallbackQuery):
    user_id = query.from_user.id
    chat_id, ended_partner = await match_service.end_chat_for_user(user_id)
    if not chat_id:
        return await query.answer("No active chat.", show_alert=True)

    if ended_partner:
        await bot.send_message(
            ended_partner,
            (
                "⏭️ **Partner skipped**\n\n"
                "They moved to a new match.\n\n"
                "> Tap **🔍 Find a friend** when you're ready."
            ),
            reply_markup=keyboard_utils.main_menu(),
        )

    matched, new_chat_id, partner = await match_service.join_queue(user_id)
    if matched and partner:
        await bot.reply(
            query,
            await match_service.match_intro_text(partner.id),
            reply_markup=keyboard_utils.chat_controls(),
        )
        await bot.send_message(
            partner.id,
            await match_service.match_intro_text(user_id),
            reply_markup=keyboard_utils.chat_controls(),
        )
        await query.answer("New match ✨")
    else:
        await query.answer("Searching 🔍")
        await bot.reply(
            query,
            ui_copy.searching_text(),
            reply_markup=keyboard_utils.queue_searching(),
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
    await query.answer("Blocked 🚫")
    await bot.reply(
        query,
        (
            "🚫 **Blocked**\n\n"
            "You will not match this person again."
        ),
        reply_markup=keyboard_utils.main_menu(),
    )   
    await bot.send_message(
        partner_id,
        (
            "🚫 **Chat closed**\n\n"
            "Your partner blocked further contact."
        ),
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
            "📩 **Report**\n\n"
            "Send the reason in chat.\n\n"
            "__Note: Users who abuse the platform will__"
            "__be banned permanently. Advertising__"
            "__is also not allowed!__\n__Feel free to__"
            "__contact @perchxn if you need any assistance!__"
            "> Tap **↩️ Cancel report** to go back."
        ),
        reply_markup=keyboard_utils.report_prompt(),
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
            "Ask your partner to tap 📇 Share contact too.",
            show_alert=True,
        )
        return

    await query.answer("Contacts shared 📇")
    if a_id and b_id:
        tg_a = await bot.get_users(a_id)
        tg_b = await bot.get_users(b_id)
        un_a = f"@{tg_a.username}" if tg_a.username else f"id {a_id}"
        un_b = f"@{tg_b.username}" if tg_b.username else f"id {b_id}"
        await bot.send_message(
            a_id,
            f"📇 **Contact shared**\n\nPartner: {un_b}",
            reply_markup=keyboard_utils.chat_controls(),
        )
        await bot.send_message(
            b_id,
            f"📇 **Contact shared**\n\nPartner: {un_a}",
            reply_markup=keyboard_utils.chat_controls(),
        )