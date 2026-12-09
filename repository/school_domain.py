from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import with_session
from model import SchoolDomain


class SchoolDomainRepository:
    @with_session
    async def list_domains(self, session: AsyncSession = None) -> list[SchoolDomain]:
        """List all allowed school email domains."""
        result = await session.execute(
            select(SchoolDomain).order_by(SchoolDomain.domain)
        )
        return list(result.scalars().all())

    @with_session
    async def add_domain(
        self, domain: str, session: AsyncSession = None
    ) -> SchoolDomain:
        """Add an allowed school domain."""
        row = SchoolDomain(domain=domain.lower())
        session.add(row)
        await session.commit()
        await session.refresh(row)
        return row

    @with_session
    async def remove_domain(self, domain: str, session: AsyncSession = None) -> bool:
        """Remove a school domain; returns whether a row was deleted."""
        result = await session.execute(
            delete(SchoolDomain).where(SchoolDomain.domain == domain.lower())
        )
        await session.commit()
        return result.rowcount > 0

    @with_session
    @with_session
    async def ensure_domain(self, domain: str, session: AsyncSession = None) -> None:
        """Add domain to allowlist if missing."""
        stmt = (
            pg_insert(SchoolDomain)
            .values(domain=domain.lower())
            .on_conflict_do_nothing(index_elements=["domain"])
        )
        await session.execute(stmt)
        await session.commit()

    @with_session
    async def domain_exists(self, domain: str, session: AsyncSession = None) -> bool:
        """Check if a domain is on the allowlist."""
        result = await session.execute(
            select(SchoolDomain).where(SchoolDomain.domain == domain.lower())
        )
        return result.scalar_one_or_none() is not None


school_domain_repository = SchoolDomainRepository()
