import pytest
from unittest.mock import AsyncMock, patch

from service import admin_panel_service


@pytest.mark.asyncio
async def test_admin_from_env_list():
    from app import configs

    with (
        patch.object(configs, "OWNER_ID", 1),
        patch.object(configs, "ADMIN_IDS", "42"),
        patch(
            "repository.admin_repository.get_admin_by_user_id",
            new=AsyncMock(return_value=None),
        ),
    ):
        assert await admin_panel_service.is_admin(42) is True
        assert await admin_panel_service.is_admin(99) is False


@pytest.mark.asyncio
async def test_toggle_registrations():
    with (
        patch(
            "service.admin_panel.bot_settings_repository.registrations_paused",
            new=AsyncMock(return_value=False),
        ),
        patch(
            "service.admin_panel.bot_settings_repository.set",
            new=AsyncMock(),
        ) as set_val,
    ):
        paused = await admin_panel_service.toggle_registrations()
        assert paused is True
        set_val.assert_awaited_once_with("registrations_paused", "true")
