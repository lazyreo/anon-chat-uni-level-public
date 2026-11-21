from loguru import logger

from repository import chat_repository, user_repository
from utils import profile_utils


class MatchService:
    """Queue-based random pairing."""

    async def join_queue(self, user_id: int) -> tuple[bool, int | None, object | None]:
        """
        Add user to queue or match immediately.

        Returns (matched, chat_id, partner_user).
        """
        user = await user_repository.get_user_by_user_id(user_id)
        if not user or not user.verified or user.banned:
            return False, None, None

        if user.active_chat_id:
            return True, user.active_chat_id, None

        partner = await user_repository.find_queue_partner(user_id)
        if partner:
            chat = await chat_repository.create_chat(user_id, partner.id)
            await user_repository.set_active_chat(user_id, chat.id)
            await user_repository.set_active_chat(partner.id, chat.id)
            logger.bind(chat_id=chat.id, a=user_id, b=partner.id).info("matched")
            return True, chat.id, partner

        await user_repository.set_queue(user_id, True)
        return False, None, None

    async def leave_queue(self, user_id: int) -> None:
        """Remove user from match queue."""
        await user_repository.set_queue(user_id, False)

    async def end_chat_for_user(self, user_id: int) -> tuple[int | None, int | None]:
        """End active chat; returns (chat_id, partner_id)."""
        user = await user_repository.get_user_by_user_id(user_id)
        if not user or not user.active_chat_id:
            return None, None

        chat = await chat_repository.get_chat_by_id(user.active_chat_id)
        if not chat:
            await user_repository.set_active_chat(user_id, None)
            return None, None

        partner_id = (
            chat.user_b_id if chat.user_a_id == user_id else chat.user_a_id
        )
        await chat_repository.end_chat(chat.id)
        await user_repository.set_active_chat(user_id, None)
        await user_repository.set_active_chat(partner_id, None)
        return chat.id, partner_id

    async def partner_id(self, user_id: int) -> int | None:
        """Resolve the other participant in the active chat."""
        user = await user_repository.get_user_by_user_id(user_id)
        if not user or not user.active_chat_id:
            return None
        chat = await chat_repository.get_chat_by_id(user.active_chat_id)
        if not chat or chat.ended_at:
            return None
        if chat.user_a_id == user_id:
            return chat.user_b_id
        return chat.user_a_id

    def match_intro_text(self, partner) -> str:
        """Message shown when a match starts."""
        card = profile_utils.format_card(partner)
        return (
            "You are connected with a classmate.\n\n"
            f"{card}\n\n"
            "> Messages are anonymous. Use the buttons below to control the chat."
        )


match_service = MatchService()