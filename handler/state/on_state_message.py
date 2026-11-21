from pyrogram import StopPropagation, filters
from pyrogram.client import Client
from pyrogram.types import Message

from app.exceptions import (
    DomainNotAllowedError,
    EmailAlreadyLinkedError,
    InvalidVerificationCodeError,
    RegistrationPausedError,
    VerificationAttemptsExceededError,
    VerificationExpiredError,
)
from model.enums import UserState
from repository import chat_repository, user_repository
from service import match_service, profile_service, verification_service
from utils import keyboard_utils


@Client.on_message(filters.private & filters.text & ~filters.command(""), group=0)
async def on_state_message(bot: Client, message: Message):
    """Route free-text input based on user.state."""
    user = await user_repository.get_user_by_user_id(message.from_user.id)
    if not user or user.banned:
        return

    state = user.state
    uid = user.id

    if state == UserState.awaiting_email.value:
        try:
            email = await verification_service.start_email_flow(uid, message.text)
        except RegistrationPausedError:
            await message.reply("Registrations are paused.")
            raise StopPropagation
        except DomainNotAllowedError:
            await message.reply(
                (
                    "That email is not allowed.\n\n"
                    "> Use an address on your school's approved domain."
                ),
                reply_markup=keyboard_utils.verify_resend(),
            )
            raise StopPropagation
        except EmailAlreadyLinkedError:
            await message.reply(
                (
                    "This email is already linked to another Telegram account.\n\n"
                    "> One school email can only be used once."
                ),
            )
            raise StopPropagation
        except Exception:
            await message.reply(
                "Could not send the verification email. Try again in a moment.",
            )
            raise StopPropagation

        await message.reply(
            (
                f"Code sent to `{email}`.\n\n"
                "Enter the **6-digit code** from your inbox."
            ),
            reply_markup=keyboard_utils.verify_resend(),
        )
        raise StopPropagation

    if state == UserState.awaiting_code.value:
        try:
            await verification_service.verify_code(uid, message.text)
        except InvalidVerificationCodeError:
            await message.reply(
                "That code is not correct. Try again or resend a new code.",
                reply_markup=keyboard_utils.verify_resend(),
            )
            raise StopPropagation
        except VerificationAttemptsExceededError:
            await message.reply("Too many attempts. Run /start to request a new code.")
            raise StopPropagation
        except VerificationExpiredError:
            await message.reply("Code expired. Run /start to begin again.")
            raise StopPropagation
        except EmailAlreadyLinkedError:
            await message.reply("This email is already in use.")
            raise StopPropagation

        await user_repository.set_state(uid, UserState.editing_nickname)
        await message.reply(
            "Email verified.\n\nWhat **nickname** should matches see?",
        )
        raise StopPropagation

    if state == UserState.editing_nickname.value:
        await profile_service.save_nickname(uid, message.text)
        await message.reply("What **grade or year** are you in?")
        raise StopPropagation

    if state == UserState.editing_grade.value:
        await profile_service.save_grade(uid, message.text)
        await message.reply(
            "List a few **interests** (comma-separated, e.g. soccer, coding)."
        )
        raise StopPropagation

    if state == UserState.editing_interests.value:
        await profile_service.save_interests(uid, message.text)
        await message.reply(
            "Profile saved.\n\n> Tap /start to open the main menu.",
            reply_markup=keyboard_utils.main_menu(),
        )
        raise StopPropagation

    if state == UserState.reporting.value:
        partner_id = await match_service.partner_id(uid)
        if not partner_id:
            await user_repository.set_state(uid, UserState.none)
            await message.reply("No active chat to report.")
            raise StopPropagation

        user_row = await user_repository.get_user_by_user_id(uid)
        chat_id = user_row.active_chat_id if user_row else None
        await chat_repository.create_report(
            uid, partner_id, message.text[:1000], chat_id=chat_id
        )
        await user_repository.set_state(uid, UserState.none)
        await message.reply(
            "Report submitted. Admins will review it.\n\n"
            "> You can keep chatting or tap **Stop** to leave.",
            reply_markup=keyboard_utils.chat_controls(),
        )
        raise StopPropagation