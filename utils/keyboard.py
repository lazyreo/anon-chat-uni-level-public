from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup


class KeyboardUtils:
    """Inline keyboards for main flows."""

    @staticmethod
    def main_menu() -> InlineKeyboardMarkup:
        """Home actions for verified students."""
        return InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("Find a friend", callback_data="match_find")],
                [
                    InlineKeyboardButton("My profile", callback_data="profile_view"),
                    InlineKeyboardButton("Help", callback_data="help"),
                ],
            ]
        )

    @staticmethod
    def profile_menu() -> InlineKeyboardMarkup:
        """Profile view and edit shortcuts."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Edit nickname", callback_data="profile_nick"),
                    InlineKeyboardButton("Edit grade", callback_data="profile_grade"),
                ],
                [
                    InlineKeyboardButton(
                        "Edit interests", callback_data="profile_interests"
                    )
                ],
                [InlineKeyboardButton("Main menu", callback_data="start")],
            ]
        )

    @staticmethod
    def chat_controls() -> InlineKeyboardMarkup:
        """In-chat actions while matched."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Next", callback_data="chat_next"),
                    InlineKeyboardButton("Stop", callback_data="chat_stop"),
                ],
                [
                    InlineKeyboardButton("Report", callback_data="chat_report"),
                    InlineKeyboardButton("Block", callback_data="chat_block"),
                ],
                [
                    InlineKeyboardButton(
                        "Share contact", callback_data="chat_share_contact"
                    )
                ],
            ]
        )

    @staticmethod
    def verify_code() -> InlineKeyboardMarkup:
        """While waiting for verification code."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Resend code", callback_data="verify_resend"),
                    InlineKeyboardButton("Main menu", callback_data="start"),
                ],
            ]
        )

    @staticmethod
    def verify_email() -> InlineKeyboardMarkup:
        """While waiting for school email."""
        return InlineKeyboardMarkup(
            [[InlineKeyboardButton("Main menu", callback_data="start")]]
        )

    @staticmethod
    def profile_setup_cancel() -> InlineKeyboardMarkup:
        """Cancel profile setup step."""
        return InlineKeyboardMarkup(
            [[InlineKeyboardButton("Main menu", callback_data="start")]]
        )

    @staticmethod
    def report_prompt() -> InlineKeyboardMarkup:
        """While entering a report reason."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "Cancel report", callback_data="report_cancel"
                    ),
                    InlineKeyboardButton("Main menu", callback_data="start"),
                ],
            ]
        )

    @staticmethod
    def admin_dashboard(registrations_paused: bool) -> InlineKeyboardMarkup:
        """Admin home: stats + navigation."""
        reg_btn = (
            "Resume registrations" if registrations_paused else "Pause registrations"
        )
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Reports", callback_data="admin_reports:0"),
                    InlineKeyboardButton("Users & ban", callback_data="admin_users"),
                ],
                [
                    InlineKeyboardButton("Domains", callback_data="admin_domains"),
                    InlineKeyboardButton(reg_btn, callback_data="admin_reg_toggle"),
                ],
                [InlineKeyboardButton("Refresh", callback_data="admin_refresh")],
                [InlineKeyboardButton("Main menu", callback_data="start")],
            ]
        )

    @staticmethod
    def admin_back() -> InlineKeyboardMarkup:
        """Return to admin dashboard."""
        return InlineKeyboardMarkup(
            [[InlineKeyboardButton("Back", callback_data="admin_menu")]]
        )

    @staticmethod
    def admin_prompt_cancel() -> InlineKeyboardMarkup:
        """Cancel an admin text prompt."""
        return InlineKeyboardMarkup(
            [[InlineKeyboardButton("Cancel", callback_data="admin_menu")]]
        )

    @staticmethod
    def admin_users_menu() -> InlineKeyboardMarkup:
        """Ban/unban entry points."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "Ban by email", callback_data="admin_ban_prompt"
                    ),
                    InlineKeyboardButton(
                        "Unban by email", callback_data="admin_unban_prompt"
                    ),
                ],
                [InlineKeyboardButton("Back", callback_data="admin_menu")],
            ]
        )

    @staticmethod
    def admin_domains_menu() -> InlineKeyboardMarkup:
        """Domain allowlist actions."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "Add domain", callback_data="admin_domain_add"
                    ),
                    InlineKeyboardButton(
                        "Remove domain", callback_data="admin_domain_remove"
                    ),
                ],
                [InlineKeyboardButton("Back", callback_data="admin_menu")],
            ]
        )

    @staticmethod
    def queue_searching() -> InlineKeyboardMarkup:
        """Cancel waiting in match queue."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Cancel search", callback_data="match_cancel"),
                    InlineKeyboardButton("Main menu", callback_data="start"),
                ],
            ]
        )

    @staticmethod
    def help_nav() -> InlineKeyboardMarkup:
        """Help screen navigation."""
        return InlineKeyboardMarkup(
            [[InlineKeyboardButton("Main menu", callback_data="start")]]
        )


keyboard_utils = KeyboardUtils()
