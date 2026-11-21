from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from app.exceptions import ResendCooldownError, VerificationExpiredError
from repository import user_repository
from service import verification_service
from utils import keyboard_utils


@Client.on_callback_query(filters.regex("^verify_resend$"))
async def verify_resend(bot: Client, query: CallbackQuery):
    user_id = query.from_user.id
    user = await user_repository.get_user_by_user_id(user_id)
    if not user:
        return await query.answer("Run /start first.", show_alert=True)

    try:
        await verification_service.resend_code(user_id)
    except ResendCooldownError:
        return await query.answer(
            "Please wait before resending.", show_alert=True
        )
    except VerificationExpiredError:
        return await query.answer(
            "Code expired. Run /start again.", show_alert=True
        )

    await query.answer("Code resent.")
    await bot.reply(
        query,
        "A new code was sent to your email.",
        reply_markup=keyboard_utils.verify_resend(),
    )