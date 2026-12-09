from repository import (
    bot_settings_repository,
    chat_repository,
    user_repository,
)


class AdminPanelService:
    """Admin stats and settings."""

    async def is_admin(self, user_id: int) -> bool:
        """Env ADMIN_IDS plus DB admins table."""
        from app import configs
        from repository import admin_repository

        if user_id in configs.admin_id_list or user_id == configs.OWNER_ID:
            return True
        return await admin_repository.get_admin_by_user_id(user_id) is not None

    def is_owner(self, user_id: int) -> bool:
        """Bot owner only (domain allowlist management)."""
        from app import configs

        return user_id == configs.OWNER_ID

    async def toggle_registrations(self) -> bool:
        """Flip pause flag; returns new paused state."""
        paused = await bot_settings_repository.registrations_paused()
        await bot_settings_repository.set(
            "registrations_paused", "false" if paused else "true"
        )
        return not paused

    async def dashboard_text(self) -> str:
        """Admin home with embedded stats."""
        total = await user_repository.get_users_count()
        verified = await user_repository.count_verified()
        active = await chat_repository.count_active_chats()
        matches_today = await chat_repository.count_matches_today()
        reports = await chat_repository.count_open_reports()
        paused = await bot_settings_repository.registrations_paused()
        reg = "Paused" if paused else "Open"
        return (
            "🛠 **Admin dashboard**\n\n"
            f"Users: {total}\n"
            f"Verified: {verified}\n"
            f"Active chats: {active}\n"
            f"Matches today: {matches_today}\n"
            f"Open reports: {reports}\n"
            f"Registrations: {reg}\n\n"
            "> Use the buttons below to manage the bot."
        )

    async def stats_text(self) -> str:
        """Alias kept for tests."""
        return await self.dashboard_text()

    async def list_domains_text(self) -> str:
        """Formatted allowlist for admins."""
        from repository import school_domain_repository

        domains = await school_domain_repository.list_domains()
        if not domains:
            return (
                "**School domains**\n\n"
                "No domains yet.\n\n"
                "> Tap **➕ Add domain** and enter e.g. `school.edu`"
            )
        lines = "\n".join(f"• `{d.domain}`" for d in domains)
        return f"**School domains**\n\n{lines}"


admin_panel_service = AdminPanelService()
