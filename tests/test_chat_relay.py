import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from service import chat_relay_service


@pytest.mark.asyncio
async def test_relay_text_does_not_forward():
    bot = AsyncMock()
    msg = MagicMock()
    msg.text = "hello"
    msg.photo = None
    msg.sticker = None
    msg.voice = None
    msg.audio = None
    msg.video = None
    msg.document = None
    msg.animation = None

    ok = await chat_relay_service.relay_message(bot, msg, 99)
    assert ok is True
    bot.send_message.assert_awaited_once_with(99, "hello")
    assert not hasattr(bot, "forward_messages") or not bot.forward_messages.called


@pytest.mark.asyncio
async def test_share_contact_requires_both():
    chat_pending = type(
        "C",
        (),
        {"user_a_share": True, "user_b_share": False, "user_a_id": 1, "user_b_id": 2},
    )()
    with patch(
        "service.chat_relay.chat_repository.set_share_consent",
        new=AsyncMock(return_value=chat_pending),
    ):
        ready, a, b = await chat_relay_service.try_share_contacts(1, 1)
        assert ready is False

    chat_ready = type(
        "C",
        (),
        {"user_a_share": True, "user_b_share": True, "user_a_id": 1, "user_b_id": 2},
    )()
    with patch(
        "service.chat_relay.chat_repository.set_share_consent",
        new=AsyncMock(return_value=chat_ready),
    ):
        ready, a, b = await chat_relay_service.try_share_contacts(1, 1)
        assert ready is True
        assert (a, b) == (1, 2)
