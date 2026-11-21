from loguru import logger

from app import configs


class ResendClient:
    """Thin wrapper around the Resend Python SDK for verification emails."""

    async def send_verification_email(self, to_email: str, code: str) -> bool:
        """Send a 6-digit verification code to the student's school email."""
        if not configs.RESEND_API_KEY or not configs.RESEND_FROM:
            logger.warning("Resend not configured; skipping email send")
            return False

        import resend

        resend.api_key = configs.RESEND_API_KEY

        body = (
            f"Your school chat verification code is: **{code}**\n\n"
            f"It expires in {configs.VERIFICATION_CODE_EXPIRY_MINUTES} minutes."
        )

        try:
            resend.Emails.send(
                {
                    "from": configs.RESEND_FROM,
                    "to": [to_email],
                    "subject": "Your school chat verification code",
                    "text": body.replace("**", ""),
                    "html": (
                        "<p>Your school chat verification code is: "
                        f"<strong>{code}</strong></p>"
                        f"<p>It expires in {configs.VERIFICATION_CODE_EXPIRY_MINUTES} "
                        "minutes.</p>"
                    ),
                }
            )
            return True
        except Exception as exc:
            logger.bind(to=to_email).error(f"Resend send failed: {exc}")
            raise


resend_client = ResendClient()
