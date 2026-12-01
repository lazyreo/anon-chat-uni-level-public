import asyncio
from typing import Any

from loguru import logger

from app import configs


def _resend_message_id(result: Any) -> str | None:
    if result is None:
        return None
    if isinstance(result, dict):
        return result.get("id")
    return getattr(result, "id", None)


def _verification_email_bodies(code: str, expiry_minutes: int) -> tuple[str, str, str]:
    """Plain text, HTML, and subject for the verification email."""
    subject = "Your school chat verification code"

    text = (
        ""
    )

    html = f"""\
<p>👋 <strong>You're almost ready to meet your people!</strong></p>

<p>Thanks for joining <strong>School Chat</strong>!</p>

<p>
  Whether you're looking to connect with batchmates, meet seniors and juniors,
  find study buddies, get academic advice, or simply have a conversation,
  you're just one step away.
</p>

<p>✉️ <strong>Verify your school email</strong></p>

<p>
  Copy the verification code below and send it to the
  <strong>School Chat Telegram bot</strong> to verify your school email
  and unlock matching.
</p>

<div style="background:#f4f4f5;padding:20px 24px;border-radius:12px;text-align:center;margin:24px 0;">
  <p style="margin:0 0 10px;font-size:14px;color:#71717a;">
    Your verification code
  </p>
  <p style="margin:0;font-size:34px;font-family:ui-monospace,Menlo,Consolas,monospace;letter-spacing:8px;font-weight:700;color:#18181b;user-select:all;-webkit-user-select:all;">
    {code}
  </p>
</div>

<p style="color:#71717a;font-size:14px;">
  ⏱️ This code expires in <strong>{expiry_minutes} minutes</strong>.
</p>


<p style="color:#a1a1aa;font-size:13px;">
  Didn't request this verification? You can safely ignore this email.
</p>
"""

    return subject, text, html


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