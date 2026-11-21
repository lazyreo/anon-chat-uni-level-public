from pyrogram.types import Message

from repository import chat_repository, user_repository


class ChatRelayService:
    """Anonymous message relay between matched users."""

    async def partner_for_relay(self, user_id: int) -> int | None:
        """Partner id when user has an active, non-ended chat."""
        user = await user_repository.get_user_by_user_id(user_id)
        if not user or not user.active_chat_id:
            return None
        chat = await chat_repository.get_chat_by_id(user.active_chat_id)
        if not chat or chat.ended_at:
            return None
        if chat.user_a_id == user_id:
            return chat.user_b_id
        return chat.user_a_id

    async def relay_message(self, bot, message: Message, partner_id: int) -> bool:
        """Copy message content to partner without exposing sender identity."""
        chat_id = partner_id

        if message.text:
            await bot.send_message(chat_id, message.text)
            return True
        if message.photo:
            await bot.send_photo(
                chat_id,
                message.photo[-1].file_id,
                caption=message.caption,
            )
            return True
        if message.sticker:
            await bot.send_sticker(chat_id, message.sticker.file_id)
            return True
        if message.voice:
            await bot.send_voice(
                chat_id,
                message.voice.file_id,
                caption=message.caption,
            )
            return True
        if message.audio:
            await bot.send_audio(
                chat_id,
                message.audio.file_id,
                caption=message.caption,
            )
            return True
        if message.video:
            await bot.send_video(
                chat_id,
                message.video.file_id,
                caption=message.caption,
            )
            return True
        if message.document:
            await bot.send_document(
                chat_id,
                message.document.file_id,
                caption=message.caption,
            )
            return True
        if message.animation:
            await bot.send_animation(
                chat_id,
                message.animation.file_id,
                caption=message.caption,
            )
            return True
        await bot.send_message(
            chat_id,
            "Your partner sent a message type that could not be relayed.",
        )
        return False

    async def try_share_contacts(
        self, chat_id: int, user_id: int
    ) -> tuple[bool, int | None, int | None]:
        """
        Record share consent; if both agreed, return ids to exchange.

        Returns (both_ready, user_a_id, user_b_id).
        """
        chat = await chat_repository.set_share_consent(chat_id, user_id)
        if not chat:
            return False, None, None
        if chat.user_a_share and chat.user_b_share:
            return True, chat.user_a_id, chat.user_b_id
        return False, None, None


chat_relay_service = ChatRelayService()
