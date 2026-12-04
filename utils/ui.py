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
            "Whether you're here just to know "
            "your cohort mates, find a study buddy, make new friends or have a listening ear, "
            "this is the chat bot for you. While conversations are anonymous, you're more than "
            "welcome to exchange contacts after a quick chat (do stay safe though)!\n\n"
            "✉️ **Verify your email**\n"
            "Send your school address in chat.\n"
            "Example: `you@yourschool.edu`\n\n"
        )

    @staticmethod
    def searching_text() -> str:
        return (
            "🔍 **Searching…**\n\n"
            "Looking for another student to match you with... Hold on!\n\n"
            "> This may take a while! Keep your notifications on!"
        )

    @staticmethod
    def matched_text(profile_card: str) -> str:
        return (
            "✨ **Matched!**\n\n"
            f"{profile_card}\n\n"
            "> You have been matched, have fun!"
        )

    @staticmethod
    def chat_ended_text(    ) -> str:
        return (
            "👋 **Chat ended**\n\n" 
            "I hope you enjoyed it :)"
            "You can start a new match anytime.\n\n"
            "> Tap **🔍 Find a friend** below."
        )


ui_copy = UiCopy()