from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from app.exceptions import EmailDeliveryError, ResendCooldownError, VerificationExpiredError
from repository import user_repository
from service import verification_service
from utils import keyboard_utils, ui_copy


@Client.on_callback_query(filters.regex("^verify_resend$"))
async def verify_resend(bot: Client, query: CallbackQuery):
    user_id = query.from_user.id
    user = await user_repository.get_user_by_user_id(user_id)
    if not user:
        return await query.answer("Send /start first.", show_alert=True)

    try:
        await verification_service.resend_code(user_id)
    except ResendCooldownError as exc:
        if exc.seconds_remaining is not None:
            text = f"⏳ Wait {exc.seconds_remaining}s before resending."
        else:
            text = "⏳ Wait before resending."
        return await query.answer(text, show_alert=True)
    except VerificationExpiredError:
        return await query.answer("Code expired. Send /start.", show_alert=True)
    except EmailDeliveryError:
        return await query.answer(
            "Could not send email. Check Resend/domain settings.",
            show_alert=True,
        )

    await query.answer("Code resent ✉️")
    await bot.reply(
        query,
        ui_copy.verify_resend_text(),
        reply_markup=keyboard_utils.verify_code(),
    )