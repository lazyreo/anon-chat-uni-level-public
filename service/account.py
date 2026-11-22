from repository import user_repository, verification_repository


class AccountService:
    async def logout(self, user_id: int) -> int | None:
        """End chat/queue, clear verification, unlink email. Returns partner id if any."""
        from .match import match_service

        await match_service.leave_queue(user_id)
        _, partner_id = await match_service.end_chat_for_user(user_id)
        await verification_repository.delete_for_user(user_id)
        await user_repository.clear_account_session(user_id)
        return partner_id


account_service = AccountService()