import asyncio
from typing import Any

from loguru import logger

from app import configs
from utils.ui import ui_copy


def _resend_message_id(result: Any) -> str | None:
    if result is None:
        return None
    if isinstance(result, dict):
        return result.get("id")
    return getattr(result, "id", None)


def _verification_email_bodies(code: str, expiry_minutes: int) -> tuple[str, str, str]:
    """Plain text, HTML, and subject for the verification email."""
    return (
        ui_copy.verification_email_subject(),
        ui_copy.verification_email_text(code, expiry_minutes),
        ui_copy.verification_email_html(code, expiry_minutes),
    )


class ResendClient:
    """Thin wrapper around the Resend Python SDK for verification emails."""

    async def send_verification_email(self, to_email: str, code: str) -> str | None:
        """Send a 6-digit verification code. Returns Resend message id on success."""
        if not configs.RESEND_API_KEY or not configs.RESEND_FROM:
            logger.warning("Resend not configured; skipping email send")
            return None

        import resend

        resend.api_key = configs.RESEND_API_KEY

        expiry = configs.VERIFICATION_CODE_EXPIRY_MINUTES
        subject, text_body, html_body = _verification_email_bodies(code, expiry)

        payload = {
            "from": configs.RESEND_FROM,
            "to": [to_email],
            "subject": subject,
            "text": text_body,
            "html": html_body,
        }

        logger.bind(to=to_email, from_addr=configs.RESEND_FROM).info(
            "Calling Resend API to send verification email"
        )

        try:
            result = await asyncio.to_thread(resend.Emails.send, payload)
        except Exception as exc:
            logger.bind(to=to_email, from_addr=configs.RESEND_FROM).error(
                "Resend send failed: {}", exc
            )
            raise

        message_id = _resend_message_id(result)
        log = logger.bind(to=to_email, resend_id=message_id, from_addr=configs.RESEND_FROM)
        if message_id:
            log.info("Resend accepted verification email (check dashboard for delivery)")
        else:
            log.warning("Resend returned no message id: {!r}", result)

        return message_id


resend_client = ResendClient()