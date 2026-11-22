class SchoolChatError(Exception):
    """Base error for school chat bot domain logic."""


class DomainNotAllowedError(SchoolChatError):
    """Email domain is not on the allowed school list."""


class EmailAlreadyLinkedError(SchoolChatError):
    """School email is already linked to another Telegram account."""


class VerificationExpiredError(SchoolChatError):
    """Verification code has expired."""


class VerificationAttemptsExceededError(SchoolChatError):
    """Too many failed verification attempts."""


class ResendCooldownError(SchoolChatError):
    """Verification email was sent too recently."""

    def __init__(self, seconds_remaining: int | None = None):
        self.seconds_remaining = seconds_remaining
        if seconds_remaining is not None:
            super().__init__(f"Wait {seconds_remaining} seconds before resending.")
        else:
            super().__init__("Verification email was sent too recently.")


class RegistrationPausedError(SchoolChatError):
    """New registrations are paused by admin."""


class InvalidVerificationCodeError(SchoolChatError):
    """Supplied verification code does not match."""


class EmailDeliveryError(SchoolChatError):
    """Verification email could not be sent."""
