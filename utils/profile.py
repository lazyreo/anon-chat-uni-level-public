from model import User


class ProfileUtils:
    """Format student profiles for display."""

    @staticmethod
    def format_card(user: User) -> str:
        """Short anonymous profile shown on match."""
        nickname = user.nickname or "Student"
        grade = user.grade or "—"
        interests = user.interests or "—"
        return (
            f"👤 **{nickname}**\n"
            f"📚 Grade: {grade}\n"
            f"✨ Interests: {interests}"
        )

    @staticmethod
    def is_complete(user: User) -> bool:
        """Whether required profile fields are set."""
        return bool(user.nickname and user.grade and user.interests)


profile_utils = ProfileUtils()
