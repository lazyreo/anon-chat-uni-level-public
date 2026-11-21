import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch

from app.exceptions import (
    DomainNotAllowedError,
    EmailAlreadyLinkedError,
    InvalidVerificationCodeError,
    ResendCooldownError,
)
from service import verification_service


@pytest.mark.asyncio
async def test_start_rejects_unknown_domain():
    with (
        patch(
            "service.verification.bot_settings_repository.registrations_paused",
            new=AsyncMock(return_value=False),
        ),
        patch(
            "service.verification.school_domain_repository.domain_exists",
            new=AsyncMock(return_value=False),
        ),
    ):
        with pytest.raises(DomainNotAllowedError):
            await verification_service.start_email_flow(1, "a@unknown.edu")


@pytest.mark.asyncio
async def test_start_rejects_email_already_linked():
    other = type("U", (), {"id": 99})()
    with (
        patch(
            "service.verification.bot_settings_repository.registrations_paused",
            new=AsyncMock(return_value=False),
        ),
        patch(
            "service.verification.school_domain_repository.domain_exists",
            new=AsyncMock(return_value=True),
        ),
        patch(
            "service.verification.user_repository.get_user_by_email",
            new=AsyncMock(return_value=other),
        ),
        patch(
            "service.verification.user_repository.get_user_by_user_id",
            new=AsyncMock(return_value=type("U", (), {"id": 1, "banned": False})()),
        ),
    ):
        with pytest.raises(EmailAlreadyLinkedError):
            await verification_service.start_email_flow(1, "a@school.edu")


@pytest.mark.asyncio
async def test_verify_code_success():
    row = type(
        "V",
        (),
        {
            "id": 1,
            "email": "a@school.edu",
            "code": "123456",
            "attempts": 0,
            "expires_at": datetime.utcnow() + timedelta(minutes=5),
        },
    )()
    with (
        patch(
            "service.verification.verification_repository.get_active_for_user",
            new=AsyncMock(return_value=row),
        ),
        patch(
            "service.verification.user_repository.get_user_by_email",
            new=AsyncMock(return_value=None),
        ),
        patch(
            "service.verification.user_repository.mark_verified",
            new=AsyncMock(),
        ) as mark,
        patch(
            "service.verification.verification_repository.delete_for_user",
            new=AsyncMock(),
        ),
    ):
        email = await verification_service.verify_code(1, "123456")
        assert email == "a@school.edu"
        mark.assert_awaited_once()


@pytest.mark.asyncio
async def test_verify_code_wrong():
    row = type(
        "V",
        (),
        {
            "id": 1,
            "email": "a@school.edu",
            "code": "123456",
            "attempts": 0,
            "expires_at": datetime.utcnow() + timedelta(minutes=5),
        },
    )()
    with (
        patch(
            "service.verification.verification_repository.get_active_for_user",
            new=AsyncMock(return_value=row),
        ),
        patch(
            "service.verification.verification_repository.increment_attempts",
            new=AsyncMock(return_value=1),
        ),
    ):
        with pytest.raises(InvalidVerificationCodeError):
            await verification_service.verify_code(1, "000000")


@pytest.mark.asyncio
async def test_resend_cooldown():
    row = type(
        "V",
        (),
        {
            "id": 1,
            "email": "a@school.edu",
            "code": "123456",
            "last_sent_at": datetime.utcnow(),
        },
    )()
    with patch(
        "service.verification.verification_repository.get_active_for_user",
        new=AsyncMock(return_value=row),
    ):
        with pytest.raises(ResendCooldownError):
            await verification_service.resend_code(1)
