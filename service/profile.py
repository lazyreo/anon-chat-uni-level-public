from model.enums import UserState
from repository import email_profile_repository, user_repository


class ProfileService:
    """Short student profile setup."""

    async def save_nickname(
        self, user_id: int, nickname: str, *, advance: bool = True
    ) -> None:
        """Store nickname; advance onboarding when advance is True."""
        await user_repository.update_profile(user_id, nickname=nickname.strip()[:64])
        if advance:
            await user_repository.set_state(user_id, UserState.editing_gender)
        else:
            await user_repository.set_state(user_id, UserState.none)

    async def save_gender(
        self, user_id: int, gender: str, *, advance: bool = True
    ) -> None:
        """Store gender identity."""
        await user_repository.update_profile(user_id, gender=gender.strip()[:32])
        if advance:
            await user_repository.set_state(user_id, UserState.editing_grade)
        else:
            await user_repository.set_state(user_id, UserState.none)

    async def save_grade(
        self, user_id: int, grade: str, *, advance: bool = True
    ) -> None:
        """Store year of study."""
        await user_repository.update_profile(user_id, grade=grade.strip()[:32])
        if advance:
            await user_repository.set_state(user_id, UserState.editing_school)
        else:
            await user_repository.set_state(user_id, UserState.none)

    async def save_school(
        self, user_id: int, school: str, *, advance: bool = True
    ) -> None:
        """Store SMU school."""
        await user_repository.update_profile(user_id, school=school.strip()[:32])
        if advance:
            await user_repository.set_state(user_id, UserState.editing_interests)
        else:
            await user_repository.set_state(user_id, UserState.none)

    async def save_interests(self, user_id: int, interests: str) -> None:
        """Store interests and clear editing state."""
        await user_repository.update_profile(
            user_id, interests=interests.strip()[:500]
        )
        await user_repository.set_state(user_id, UserState.none)

    async def needs_profile(self, user_id: int) -> bool:
        """True when verified but profile incomplete."""
        user = await user_repository.get_user_by_user_id(user_id)
        if not user or not user.verified:
            return False
        return not await user_repository.profile_complete(user_id)

    async def restart_onboarding(self, user_id: int) -> None:
        """Clear stored profile fields and prompt from nickname onward."""
        user = await user_repository.get_user_by_user_id(user_id)
        if user and user.email:
            await email_profile_repository.reset_fields(user.email)
        await user_repository.set_state(user_id, UserState.editing_nickname)


profile_service = ProfileService()