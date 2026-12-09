from repository.email_profile import ProfileFields


class ProfileUtils:
    """Format student profiles for display."""

    @staticmethod
    def format_card(fields: ProfileFields) -> str:
        """Short anonymous profile shown on match."""
        nickname = fields.nickname or "Student"
        gender = fields.gender or "—"
        grade = fields.grade or "—"
        school = fields.school or "—"
        interests = fields.interests or "—"
        return (
            f"👤 **{nickname}**\n"
            f"🙋 Gender: {gender}\n"
            f"📚 Year: {grade}\n"
            f"🏛️ School: {school}\n"
            f"✨ Interests: {interests}"
        )


profile_utils = ProfileUtils()