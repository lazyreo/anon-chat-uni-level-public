class UiCopy:
    """Shared user-facing screen copy."""

    @staticmethod
    def main_menu_text(nickname: str, grade: str) -> str:
        return (
            "**Main menu**\n\n"
            f"Nickname: {nickname}\n"
            f"Grade: {grade}\n\n"
            "> Pick an option below."
        )

    @staticmethod
    def searching_text() -> str:
        return (
            "**Searching**\n\n"
            "Looking for a classmate.\n\n"
            "> You will get a new message when someone joins."
        )

    @staticmethod
    def matched_text(profile_card: str) -> str:
        return (
            "**Matched**\n\n"
            f"{profile_card}\n\n"
            "> Chat below. Controls stay on this message."
        )

    @staticmethod
    def chat_ended_text() -> str:
        return (
            "**Chat ended**\n\n"
            "You can start a new match anytime.\n\n"
            "> Tap **Find a friend** on the main menu."
        )


ui_copy = UiCopy()
