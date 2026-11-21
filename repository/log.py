from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import with_session
from model import LogTopic


class LogTopicRepository:
    @with_session
    async def get_topic_by_slug(
        self, slug: str, session: AsyncSession = None
    ) -> Optional[LogTopic]:
        result = await session.execute(select(LogTopic).where(LogTopic.slug == slug))
        return result.scalar_one_or_none()

    @with_session
    async def add_topic(
        self, slug: str, name: str, thread_id: int, session: AsyncSession = None
    ) -> LogTopic:
        topic = LogTopic(slug=slug, name=name, thread_id=thread_id)
        session.add(topic)
        await session.commit()
        return topic


log_topic_repository = LogTopicRepository()
