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
from repository import chat_repository, school_domain_repository, user_repository
from service import (
    admin_panel_service,
    match_service,
    profile_service,
    verification_service,
)
from utils import email_utils, keyboard_utils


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
            await message.reply(
                "**Signups paused**",
                reply_markup=keyboard_utils.verify_email(),
            )
            raise StopPropagation
        except DomainNotAllowedError:
            await message.reply(
                (
                    "**Domain not allowed**\n\n"
                    "Use your school email address.\n\n"
                    "> Ask an admin if your school is missing."
                ),
                reply_markup=keyboard_utils.verify_email(),
            )
            raise StopPropagation
        except EmailAlreadyLinkedError:
            await message.reply(
                ("**Email in use**\n\nThis email is tied to another Telegram account."),
                reply_markup=keyboard_utils.verify_email(),
            )
            raise StopPropagation
        except Exception:
            await message.reply(
                "Could not send email. Try again shortly.",
                reply_markup=keyboard_utils.verify_email(),
            )
            raise StopPropagation

        await message.reply(
            (
                f"**Check your inbox**\n\n"
                f"Code sent to `{email}`.\n\n"
                "Send the **6-digit code** here."
            ),
            reply_markup=keyboard_utils.verify_code(),
        )
        raise StopPropagation

    if state == UserState.awaiting_code.value:
        try:
            await verification_service.verify_code(uid, message.text)
        except InvalidVerificationCodeError:
            await message.reply(
                "**Wrong code**\n\nTry again or tap **Resend code**.",
                reply_markup=keyboard_utils.verify_code(),
            )
            raise StopPropagation
        except VerificationAttemptsExceededError:
            await message.reply(
                "**Too many tries**\n\nTap **Main menu** and verify again.",
                reply_markup=keyboard_utils.verify_code(),
            )
            raise StopPropagation
        except VerificationExpiredError:
            await message.reply(
                "**Code expired**\n\nTap **Main menu** to start over.",
                reply_markup=keyboard_utils.verify_code(),
            )
            raise StopPropagation
        except EmailAlreadyLinkedError:
            await message.reply(
                "**Email in use**",
                reply_markup=keyboard_utils.verify_code(),
            )
            raise StopPropagation

        await user_repository.set_state(uid, UserState.editing_nickname)
        await message.reply(
            "**Profile nickname**\n\nSend a nickname for matches.",
            reply_markup=keyboard_utils.profile_setup_cancel(),
        )
        raise StopPropagation

    if state == UserState.editing_nickname.value:
        onboarding = not (user.grade and user.interests)
        await profile_service.save_nickname(uid, message.text, advance=onboarding)
        if onboarding:
            await message.reply(
                "**Profile grade**\n\nSend your grade or year.",
                reply_markup=keyboard_utils.profile_setup_cancel(),
            )
        else:
            await message.reply(
                "**Nickname updated**",
                reply_markup=keyboard_utils.profile_menu(),
            )
        raise StopPropagation

    if state == UserState.editing_grade.value:
        onboarding = not user.interests
        await profile_service.save_grade(uid, message.text, advance=onboarding)
        if onboarding:
            await message.reply(
                "**Profile interests**\n\nSend a few interests, comma-separated.",
                reply_markup=keyboard_utils.profile_setup_cancel(),
            )
        else:
            await message.reply(
                "**Grade updated**",
                reply_markup=keyboard_utils.profile_menu(),
            )
        raise StopPropagation

    if state == UserState.editing_interests.value:
        await profile_service.save_interests(uid, message.text)
        kb = (
            keyboard_utils.main_menu()
            if await user_repository.profile_complete(uid)
            else keyboard_utils.profile_menu()
        )
        await message.reply(
            "**Interests updated**",
            reply_markup=kb,
        )
        raise StopPropagation

    if state == UserState.reporting.value:
        partner_id = await match_service.partner_id(uid)
        if not partner_id:
            await user_repository.set_state(uid, UserState.none)
            await message.reply(
                "**No active chat**",
                reply_markup=keyboard_utils.main_menu(),
            )
            raise StopPropagation

        user_row = await user_repository.get_user_by_user_id(uid)
        chat_id = user_row.active_chat_id if user_row else None
        await chat_repository.create_report(
            uid, partner_id, message.text[:1000], chat_id=chat_id
        )
        await user_repository.set_state(uid, UserState.none)
        await message.reply(
            "**Report sent**\n\nAdmins will review it.\n\n> You can keep chatting.",
            reply_markup=keyboard_utils.chat_controls(),
        )
        raise StopPropagation

    if state == UserState.admin_add_domain.value:
        if not await admin_panel_service.is_admin(uid):
            return
        domain = email_utils.normalize(message.text).replace("@", "")
        if not domain or " " in domain:
            await message.reply(
                "**Invalid domain**",
                reply_markup=keyboard_utils.admin_prompt_cancel(),
            )
            raise StopPropagation
        try:
            await school_domain_repository.add_domain(domain)
            msg = f"**Added** `{domain}`"
        except Exception:
            msg = "**Could not add**\n\nDomain may already exist."
        await user_repository.set_state(uid, UserState.none)
        await message.reply(msg, reply_markup=keyboard_utils.admin_domains_menu())
        raise StopPropagation

    if state == UserState.admin_remove_domain.value:
        if not await admin_panel_service.is_admin(uid):
            return
        domain = email_utils.normalize(message.text).replace("@", "")
        removed = await school_domain_repository.remove_domain(domain)
        await user_repository.set_state(uid, UserState.none)
        text = f"**Removed** `{domain}`" if removed else "**Not found**"
        await message.reply(text, reply_markup=keyboard_utils.admin_domains_menu())
        raise StopPropagation

    if state == UserState.admin_ban_email.value:
        if not await admin_panel_service.is_admin(uid):
            return
        email = email_utils.normalize(message.text)
        if not email_utils.is_valid_format(email):
            await message.reply(
                "**Invalid email**",
                reply_markup=keyboard_utils.admin_prompt_cancel(),
            )
            raise StopPropagation
        ok = await user_repository.ban_by_email(email)
        await user_repository.set_state(uid, UserState.none)
        text = f"**Banned** `{email}`" if ok else "**No user** with that email."
        await message.reply(text, reply_markup=keyboard_utils.admin_users_menu())
        raise StopPropagation

    if state == UserState.admin_unban_email.value:
        if not await admin_panel_service.is_admin(uid):
            return
        email = email_utils.normalize(message.text)
        if not email_utils.is_valid_format(email):
            await message.reply(
                "**Invalid email**",
                reply_markup=keyboard_utils.admin_prompt_cancel(),
            )
            raise StopPropagation
        ok = await user_repository.unban_by_email(email)
        await user_repository.set_state(uid, UserState.none)
        text = f"**Unbanned** `{email}`" if ok else "**No user** with that email."
        await message.reply(text, reply_markup=keyboard_utils.admin_users_menu())
        raise StopPropagation
