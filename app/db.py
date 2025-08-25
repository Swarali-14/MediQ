from __future__ import annotations

import os
from contextlib import contextmanager
from datetime import datetime
from typing import Generator, List, Optional

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

from .config import settings


class Base(DeclarativeBase):
    pass


class Receipt(Base):
    __tablename__ = "receipts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    source: Mapped[Optional[String]] = mapped_column(String(255), nullable=True)

    items: Mapped[List["Item"]] = relationship("Item", back_populates="receipt", cascade="all, delete-orphan")


class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    receipt_id: Mapped[int] = mapped_column(ForeignKey("receipts.id", ondelete="CASCADE"))

    name: Mapped[str] = mapped_column(String(255))
    quantity: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    batch_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    expiry_date: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)  # ISO date string

    receipt: Mapped[Receipt] = relationship("Receipt", back_populates="items")


# Ensure data directory
if settings.db.ensure_dirs and settings.db.database_url.startswith("sqlite"):
    url = settings.db.database_url.replace("sqlite:///", "")
    dirpath = os.path.dirname(url)
    if dirpath:
        os.makedirs(dirpath, exist_ok=True)

engine = create_engine(settings.db.database_url, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


@contextmanager
def get_session() -> Generator:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()