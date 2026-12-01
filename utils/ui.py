class UiCopy:
    """Shared user-facing screen copy."""

    @staticmethod
    def main_menu_text(nickname: str, grade: str) -> str:
        return (
            "🏠 **Home**\n\n"
            f"🏷️ Nickname: {nickname}\n"
            f"📚 Grade: {grade}\n\n"
            "> Pick an option below."
        )

    @staticmethod
    def welcome_verify_text() -> str:
        return (
            "👋 **Welcome!**\n\n"
            "Welcome to the SMU Match Bot—to match with others in the same/different faculty!\n\n"
            "You can choose to match with batchmates, seniors or juniors, whether you want to meet new ppl, get academic advice, find study buddies or just have a quick convo! :D\n\n"
            "✉️ **Verify your email**\n"
            "Send your school address in chat.\n"
            "Example: `you@yourschool.edu`\n\n"
        )

    @staticmethod
    def searching_text() -> str:
        return (
            "🔍 **Searching…**\n\n"
            "Looking for a classmate.\n\n"
            "> You'll get a new message when someone joins."
        )

    @staticmethod
    def matched_text(profile_card: str) -> str:
        return (
            "✨ **Matched!**\n\n"
            f"{profile_card}\n\n"
            "> Chat below. Controls stay on this message."
        )

    @staticmethod
    def chat_ended_text() -> str:
        return (
            "👋 **Chat ended**\n\n"
            "You can start a new match anytime.\n\n"
            "> Tap **🔍 Find a friend** below."
        )


ui_copy = UiCopy()