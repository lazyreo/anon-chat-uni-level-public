import pytest
from unittest.mock import AsyncMock, patch

from service import match_service


@pytest.mark.asyncio
async def test_join_queue_waits_when_no_partner():
    user = type(
        "U",
        (),
        {"verified": True, "banned": False, "active_chat_id": None},
    )()
    with (
        patch(
            "service.match.user_repository.get_user_by_user_id",
            new=AsyncMock(return_value=user),
        ),
        patch(
            "service.match.user_repository.find_queue_partner",
            new=AsyncMock(return_value=None),
        ),
        patch(
            "service.match.user_repository.set_queue",
            new=AsyncMock(),
        ) as set_q,
    ):
        matched, chat_id, partner = await match_service.join_queue(10)
        assert matched is False
        assert chat_id is None
        set_q.assert_awaited_once_with(10, True)


@pytest.mark.asyncio
async def test_join_queue_pairs_immediately():
    user = type(
        "U",
        (),
        {"verified": True, "banned": False, "active_chat_id": None},
    )()
    partner = type("U", (), {"id": 20})()
    chat = type("C", (), {"id": 5})()
    with (
        patch(
            "service.match.user_repository.get_user_by_user_id",
            new=AsyncMock(return_value=user),
        ),
        patch(
            "service.match.user_repository.find_queue_partner",
            new=AsyncMock(return_value=partner),
        ),
        patch(
            "service.match.chat_repository.create_chat",
            new=AsyncMock(return_value=chat),
        ),
        patch(
            "service.match.user_repository.set_active_chat",
            new=AsyncMock(),
        ) as set_chat,
    ):
        matched, chat_id, got = await match_service.join_queue(10)
        assert matched is True
        assert chat_id == 5
        assert got.id == 20
        assert set_chat.await_count == 2
