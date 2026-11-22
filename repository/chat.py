from datetime import datetime

from sqlalchemy import and_, delete, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import with_session
from model import ActiveChat, Report, UserBlock


class ChatRepository:
    @with_session
    async def create_chat(
        self, user_a_id: int, user_b_id: int, session: AsyncSession = None
    ) -> ActiveChat:
        """Start an active anonymous chat between two users."""
        chat = ActiveChat(user_a_id=user_a_id, user_b_id=user_b_id)
        session.add(chat)
        await session.commit()
        await session.refresh(chat)
        return chat

    @with_session
    async def get_chat_by_id(
        self, chat_id: int, session: AsyncSession = None
    ) -> ActiveChat | None:
        """Load a chat by primary key."""
        result = await session.execute(
            select(ActiveChat).where(ActiveChat.id == chat_id)
        )
        return result.scalar_one_or_none()

    @with_session
    async def end_chat(self, chat_id: int, session: AsyncSession = None) -> None:
        """Mark chat ended."""
        await session.execute(
            update(ActiveChat)
            .where(ActiveChat.id == chat_id)
            .values(ended_at=datetime.utcnow())
        )
        await session.commit()

    @with_session
    async def set_share_consent(
        self, chat_id: int, user_id: int, session: AsyncSession = None
    ) -> ActiveChat | None:
        """Record that user_id wants to share contact."""
        chat = await self.get_chat_by_id(chat_id, session=session)
        if not chat:
            return None
        if chat.user_a_id == user_id:
            chat.user_a_share = True
        elif chat.user_b_id == user_id:
            chat.user_b_share = True
        await session.commit()
        await session.refresh(chat)
        return chat

    @with_session
    async def are_blocked(
        self, user_a: int, user_b: int, session: AsyncSession = None
    ) -> bool:
        """True if either user has blocked the other."""
        result = await session.execute(
            select(UserBlock).where(
                or_(
                    and_(
                        UserBlock.blocker_id == user_a, UserBlock.blocked_id == user_b
                    ),
                    and_(
                        UserBlock.blocker_id == user_b, UserBlock.blocked_id == user_a
                    ),
                )
            )
        )
        return result.scalar_one_or_none() is not None

    @with_session
    async def add_block(
        self, blocker_id: int, blocked_id: int, session: AsyncSession = None
    ) -> None:
        """Persist a block relationship."""
        exists = await self.are_blocked(blocker_id, blocked_id, session=session)
        if exists:
            return
        session.add(UserBlock(blocker_id=blocker_id, blocked_id=blocked_id))
        await session.commit()

    @with_session
    async def create_report(
        self,
        reporter_id: int,
        reported_id: int,
        reason: str,
        chat_id: int | None = None,
        session: AsyncSession = None,
    ) -> Report:
        """Store a user report for admins."""
        report = Report(
            reporter_id=reporter_id,
            reported_id=reported_id,
            reason=reason,
            chat_id=chat_id,
        )
        session.add(report)
        await session.commit()
        await session.refresh(report)
        return report

    @with_session
    async def list_reports(
        self, status: str | None = "open", session: AsyncSession = None
    ) -> list[Report]:
        """List reports, optionally filtered by status."""
        stmt = select(Report).order_by(Report.id.desc())
        if status:
            stmt = stmt.where(Report.status == status)
        result = await session.execute(stmt)
        return list(result.scalars().all())

    @with_session
    async def resolve_report(
        self, report_id: int, session: AsyncSession = None
    ) -> bool:
        """Mark a report resolved."""
        result = await session.execute(select(Report).where(Report.id == report_id))
        report = result.scalar_one_or_none()
        if not report:
            return False
        report.status = "resolved"
        await session.commit()
        return True

    @with_session
    async def count_active_chats(self, session: AsyncSession = None) -> int:
        """Count chats without ended_at."""
        result = await session.execute(
            select(func.count())
            .select_from(ActiveChat)
            .where(ActiveChat.ended_at.is_(None))
        )
        return result.scalar() or 0

    @with_session
    async def count_matches_today(self, session: AsyncSession = None) -> int:
        """Count chats started today."""
        today = datetime.utcnow().date()
        result = await session.execute(
            select(func.count())
            .select_from(ActiveChat)
            .where(func.date(ActiveChat.started_at) == today)
        )
        return result.scalar() or 0

    @with_session
    async def count_open_reports(self, session: AsyncSession = None) -> int:
        """Count unresolved reports."""
        result = await session.execute(
            select(func.count()).select_from(Report).where(Report.status == "open")
        )
        return result.scalar() or 0


chat_repository = ChatRepository()
