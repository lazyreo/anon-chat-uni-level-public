from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from .base import Base


class EmailProfile(Base):
    """Match profile fields keyed by verified school email."""

    __tablename__ = "email_profiles"

    email: Mapped[str] = mapped_column(String(255), primary_key=True)
    nickname: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    gender: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    grade: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    school: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    interests: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )