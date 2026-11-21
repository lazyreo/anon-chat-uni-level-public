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


class RegistrationPausedError(SchoolChatError):
    """New registrations are paused by admin."""


class InvalidVerificationCodeError(SchoolChatError):
    """Supplied verification code does not match."""
