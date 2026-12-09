import random
import string
from datetime import datetime, timedelta

from loguru import logger

from app import configs
from app.exceptions import (
    DomainNotAllowedError,
    EmailAlreadyLinkedError,
    EmailDeliveryError,
    InvalidVerificationCodeError,
    RegistrationPausedError,
    ResendCooldownError,
    VerificationAttemptsExceededError,
    VerificationExpiredError,
)
from app.integrations import resend_client
from model.enums import UserState
from repository import (
    bot_settings_repository,
    school_domain_repository,
    user_repository,
    verification_repository,
)
from repository.verification import _seconds_since, _utc_now
from model.enums import LogTopicEnum
from utils import email_utils


class VerificationService:
    """School email verification with Resend."""

    async def _log_email_dispatch(
        self, *, to_email: str, user_id: int, resend_id: str | None, code: str, action: str
    ) -> None:
        resend_part = f"`{resend_id}`" if resend_id else "_no id returned_"
        text = (
            f"**Verification email** ({action})\n"
            f"User: `{user_id}`\n"
            f"To: `{to_email}`\n"
            f"From: `{configs.RESEND_FROM}`\n"
            f"Resend id: {resend_part}"
        )
        from service.log import log_service

        await log_service.send_log(LogTopicEnum.users, text)

    def _generate_code(self) -> str:
        """Return a random 6-digit code."""
        return "".join(random.choices(string.digits, k=6))

    async def is_allowed_school_email(self, email: str) -> bool:
        """True when the email domain is on the school allowlist."""
        domain = email_utils.domain_from_email(email)
        if not domain:
            return False
        return await school_domain_repository.domain_exists(domain)

    async def start_email_flow(self, user_id: int, email: str) -> str:
        """Validate email and send verification code."""
        if await bot_settings_repository.registrations_paused():
            raise RegistrationPausedError()

        email = email_utils.normalize(email)
        if not email_utils.is_valid_format(email):
            raise DomainNotAllowedError()

        domain = email_utils.domain_from_email(email)
        if not domain or not await school_domain_repository.domain_exists(domain):
            raise DomainNotAllowedError()

        existing = await user_repository.get_user_by_email(email)
        if existing and existing.id != user_id:
            raise EmailAlreadyLinkedError()

        user = await user_repository.get_user_by_user_id(user_id)
        if user and user.banned:
            raise RegistrationPausedError()

        code = self._generate_code()
        expires = _utc_now() + timedelta(
            minutes=configs.VERIFICATION_CODE_EXPIRY_MINUTES
        )

        try:
            resend_id = await resend_client.send_verification_email(email, code)
        except Exception:
            logger.bind(user_id=user_id, email=email).exception("verification email failed")
            raise EmailDeliveryError() from None

        if resend_id is None:
            raise EmailDeliveryError()

        await self._log_email_dispatch(
            to_email=email,
            user_id=user_id,
            resend_id=resend_id,
            code=code,
            action="initial",
        )

        await verification_repository.create(user_id, email, code, expires)
        await user_repository.set_state(user_id, UserState.awaiting_code)
        return email

    async def reset_email_entry(self, user_id: int) -> None:
        """Clear a pending code and return the user to the email step."""
        await verification_repository.delete_for_user(user_id)
        await user_repository.set_state(user_id, UserState.awaiting_email)

    async def resend_code(self, user_id: int) -> None:
        """Resend the active code if cooldown allows."""
        row = await verification_repository.get_active_for_user(user_id)
        if not row:
            raise VerificationExpiredError()

        elapsed = _seconds_since(row.last_sent_at)
        cooldown = configs.VERIFICATION_RESEND_COOLDOWN_SECONDS
        if elapsed < cooldown:
            remaining = max(1, int(cooldown - elapsed))
            raise ResendCooldownError(remaining)

        try:
            resend_id = await resend_client.send_verification_email(row.email, row.code)
        except Exception:
            logger.bind(user_id=user_id, email=row.email).exception(
                "verification resend failed"
            )
            raise EmailDeliveryError() from None

        await self._log_email_dispatch(
            to_email=row.email,
            user_id=user_id,
            resend_id=resend_id,
            code=row.code,
            action="resend",
        )
        await verification_repository.touch_sent(row.id)

    async def verify_code(self, user_id: int, code: str) -> str:
        """Check code and mark user verified; returns linked email."""
        row = await verification_repository.get_active_for_user(user_id)
        if not row:
            raise VerificationExpiredError()

        if row.attempts >= configs.VERIFICATION_MAX_ATTEMPTS:
            raise VerificationAttemptsExceededError()

        if row.expires_at < _utc_now():
            raise VerificationExpiredError()

        if code.strip() != row.code:
            attempts = await verification_repository.increment_attempts(row.id)
            logger.bind(user_id=user_id, attempts=attempts).info("bad verify code")
            raise InvalidVerificationCodeError()

        other = await user_repository.get_user_by_email(row.email)
        if other and other.id != user_id:
            raise EmailAlreadyLinkedError()

        await user_repository.mark_verified(user_id, row.email)
        await verification_repository.delete_for_user(user_id)
        return row.email


verification_service = VerificationService()
