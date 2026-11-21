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
                    InlineKeyboardButton("Edit profile", callback_data="profile_edit"),
                    InlineKeyboardButton("Help", callback_data="help"),
                ],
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
                    ),
                ],
            ]
        )

    @staticmethod
    def verify_resend() -> InlineKeyboardMarkup:
        """Resend code during verification."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "Resend code", callback_data="verify_resend"
                    ),
                    InlineKeyboardButton("Cancel", callback_data="start"),
                ],
            ]
        )

    @staticmethod
    def admin_menu(registrations_paused: bool) -> InlineKeyboardMarkup:
        """Admin panel root."""
        toggle = "Resume registrations" if registrations_paused else "Pause registrations"
        toggle_data = "admin_reg_toggle"
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Reports", callback_data="admin_reports"),
                    InlineKeyboardButton("Stats", callback_data="admin_stats"),
                ],
                [
                    InlineKeyboardButton("Domains", callback_data="admin_domains"),
                    InlineKeyboardButton("Ban email", callback_data="admin_ban_email"),
                ],
                [
                    InlineKeyboardButton("Unban email", callback_data="admin_unban_email"),
                    InlineKeyboardButton(toggle, callback_data=toggle_data),
                ],
                [InlineKeyboardButton("Back", callback_data="start")],
            ]
        )

    @staticmethod
    def queue_cancel() -> InlineKeyboardMarkup:
        """Cancel waiting in match queue."""
        return InlineKeyboardMarkup(
            [[InlineKeyboardButton("Cancel search", callback_data="match_cancel")]]
        )

    @staticmethod
    def cancel_to_start() -> InlineKeyboardMarkup:
        """Single cancel button."""
        return InlineKeyboardMarkup(
            [[InlineKeyboardButton("Cancel", callback_data="start")]]
        )


keyboard_utils = KeyboardUtils()