from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

GENDER_OPTIONS = (
    "Male",
    "Female",
    "Non-binary",
    "Other",
    "Prefer not to say",
)
YEAR_OPTIONS = ("Year 1", "Year 2", "Year 3", "Year 4", "Postgrad")
SCHOOL_OPTIONS = ("LKCSB", "SOA", "SOE", "SCIS", "SOSS", "YPHSL", "CIS")


def _option_rows(prefix: str, options: tuple[str, ...], per_row: int = 2):
    rows: list[list[InlineKeyboardButton]] = []
    row: list[InlineKeyboardButton] = []
    for i, label in enumerate(options):
        row.append(
            InlineKeyboardButton(label, callback_data=f"{prefix}:{i}")
        )
        if len(row) >= per_row:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return rows


class KeyboardUtils:
    """Inline keyboards for main flows."""

    @staticmethod
    def main_menu() -> InlineKeyboardMarkup:
        """Home actions for verified students."""
        return InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("🔍 Find a friend", callback_data="match_find")],
                [
                    InlineKeyboardButton("👤 Profile", callback_data="profile_view"),
                    InlineKeyboardButton("❓ Help", callback_data="help"),
                ],
            ]
        )

    @staticmethod
    def profile_menu() -> InlineKeyboardMarkup:
        """Profile view and edit shortcuts."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("✏️ Nickname", callback_data="profile_nick"),
                    InlineKeyboardButton("🙋 Gender", callback_data="profile_gender"),
                ],
                [
                    InlineKeyboardButton("📚 Year", callback_data="profile_grade"),
                    InlineKeyboardButton("🏛️ School", callback_data="profile_school"),
                ],
                [
                    InlineKeyboardButton(
                        "✨ Interests", callback_data="profile_interests"
                    )
                ],
                [
                    InlineKeyboardButton("🚪 Log out", callback_data="account_logout"),
                ],
                [InlineKeyboardButton("🏠 Home", callback_data="start")],
            ]
        )

    @staticmethod
    def logout_confirm() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "✅ Yes, log out", callback_data="logout_confirm"
                    ),
                    InlineKeyboardButton("↩️ Cancel", callback_data="profile_view"),
                ],
            ]
        )

    @staticmethod
    def help_menu() -> InlineKeyboardMarkup:
        """Help screen: same shortcuts as home, without Help."""
        return InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("🔍 Find a friend", callback_data="match_find")],
                [
                    InlineKeyboardButton("👤 Profile", callback_data="profile_view"),
                ],
                [InlineKeyboardButton("🏠 Home", callback_data="start")],
            ]
        )

    @staticmethod
    def chat_controls() -> InlineKeyboardMarkup:
        """In-chat actions while matched."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("⏭️ Next", callback_data="chat_next"),
                    InlineKeyboardButton("🛑 Stop", callback_data="chat_stop"),
                ],
                [
                    InlineKeyboardButton("📩 Report", callback_data="chat_report"),
                    InlineKeyboardButton("🚫 Block", callback_data="chat_block"),
                ],
                [
                    InlineKeyboardButton(
                        "📇 Share contact", callback_data="chat_share_contact"
                    )
                ],
            ]
        )

    @staticmethod
    def verify_code() -> InlineKeyboardMarkup:
        """While waiting for verification code."""
        return InlineKeyboardMarkup(
            [[InlineKeyboardButton("🔄 Resend code", callback_data="verify_resend")]]
        )

    @staticmethod
    def report_prompt() -> InlineKeyboardMarkup:
        """While entering a report reason."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "↩️ Cancel report", callback_data="report_cancel"
                    ),
                ],
            ]
        )

    @staticmethod
    def admin_dashboard(
        registrations_paused: bool, *, owner: bool = False
    ) -> InlineKeyboardMarkup:
        """Admin home: stats + navigation."""
        reg_btn = (
            "▶️ Resume registrations"
            if registrations_paused
            else "⏸️ Pause registrations"
        )
        row_domains = []
        if owner:
            row_domains.append(
                InlineKeyboardButton("🏫 Domains", callback_data="admin_domains")
            )
        row_domains.append(
            InlineKeyboardButton(reg_btn, callback_data="admin_reg_toggle")
        )
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("📋 Reports", callback_data="admin_reports:0"),
                    InlineKeyboardButton("👥 Users & ban", callback_data="admin_users"),
                ],
                row_domains,
                [InlineKeyboardButton("🔄 Refresh", callback_data="admin_refresh")],
            ]
        )

    @staticmethod
    def gender_picker(*, extra_rows: list[list[InlineKeyboardButton]] | None = None):
        rows = _option_rows("pick_g", GENDER_OPTIONS, per_row=2)
        if extra_rows:
            rows.extend(extra_rows)
        return InlineKeyboardMarkup(rows)

    @staticmethod
    def year_picker(*, extra_rows: list[list[InlineKeyboardButton]] | None = None):
        rows = _option_rows("pick_y", YEAR_OPTIONS, per_row=3)
        if extra_rows:
            rows.extend(extra_rows)
        return InlineKeyboardMarkup(rows)

    @staticmethod
    def school_picker(*, extra_rows: list[list[InlineKeyboardButton]] | None = None):
        rows = _option_rows("pick_s", SCHOOL_OPTIONS, per_row=3)
        if extra_rows:
            rows.extend(extra_rows)
        return InlineKeyboardMarkup(rows)

    @staticmethod
    def profile_back_row() -> list[list[InlineKeyboardButton]]:
        return [[InlineKeyboardButton("◀️ Profile", callback_data="profile_view")]]

    @staticmethod
    def admin_back() -> InlineKeyboardMarkup:
        """Return to admin dashboard."""
        return InlineKeyboardMarkup(
            [[InlineKeyboardButton("◀️ Back", callback_data="admin_menu")]]
        )

    @staticmethod
    def admin_prompt_cancel() -> InlineKeyboardMarkup:
        """Cancel an admin text prompt."""
        return InlineKeyboardMarkup(
            [[InlineKeyboardButton("❌ Cancel", callback_data="admin_menu")]]
        )

    @staticmethod
    def admin_users_menu() -> InlineKeyboardMarkup:
        """Ban/unban entry points."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "🚫 Ban by email", callback_data="admin_ban_prompt"
                    ),
                    InlineKeyboardButton(
                        "✅ Unban by email", callback_data="admin_unban_prompt"
                    ),
                ],
                [InlineKeyboardButton("◀️ Back", callback_data="admin_menu")],
            ]
        )

    @staticmethod
    def admin_domains_menu() -> InlineKeyboardMarkup:
        """Domain allowlist actions."""
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "➕ Add domain", callback_data="admin_domain_add"
                    ),
                    InlineKeyboardButton(
                        "➖ Remove domain", callback_data="admin_domain_remove"
                    ),
                ],
                [InlineKeyboardButton("◀️ Back", callback_data="admin_menu")],
            ]
        )

    @staticmethod
    def queue_searching() -> InlineKeyboardMarkup:
        """Cancel waiting in match queue."""
        return InlineKeyboardMarkup(
            [[InlineKeyboardButton("❌ Cancel search", callback_data="match_cancel")]]
        )


keyboard_utils = KeyboardUtils()