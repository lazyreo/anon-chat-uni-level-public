from repository.email_profile import ProfileFields


class ProfileUtils:
    """Format student profiles for display."""

    @staticmethod
    def format_card(fields: ProfileFields) -> str:
        """Short anonymous profile shown on match."""
        nickname = fields.nickname or "Student"
        grade = fields.grade or "—"
        interests = fields.interests or "—"
        return (
            f"👤 **{nickname}**\n"
            f"📚 Grade: {grade}\n"
            f"✨ Interests: {interests}"
        )


profile_utils = ProfileUtils()