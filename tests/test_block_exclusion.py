import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from repository import user_repository


@pytest.mark.asyncio
async def test_find_partner_skips_blocked():
    candidates = [
        type("U", (), {"id": 2})(),
        type("U", (), {"id": 3})(),
    ]

    async def fake_execute(stmt):
        result = MagicMock()
        result.scalars.return_value.all.return_value = candidates
        return result

    session = AsyncMock()
    session.execute = fake_execute

    with patch(
        "repository.chat_repository.are_blocked",
        new=AsyncMock(side_effect=[True, False]),
    ):
        partner = await user_repository.find_queue_partner(1, session=session)
        assert partner.id == 3
