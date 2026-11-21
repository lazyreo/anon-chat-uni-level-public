class EmailUtils:
    """Email parsing helpers for school verification."""

    @staticmethod
    def normalize(email: str) -> str:
        """Lowercase and strip whitespace."""
        return email.strip().lower()

    @staticmethod
    def domain_from_email(email: str) -> str | None:
        """Extract domain part after @."""
        email = EmailUtils.normalize(email)
        if "@" not in email:
            return None
        local, domain = email.rsplit("@", 1)
        if not local or not domain or "." not in domain:
            return None
        return domain

    @staticmethod
    def is_valid_format(email: str) -> bool:
        """Basic format check without external deps."""
        domain = EmailUtils.domain_from_email(email)
        return domain is not None


email_utils = EmailUtils()
