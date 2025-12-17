"""
Database connection management with SQLAlchemy async support.
"""

from typing import AsyncGenerator
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from ..config import settings

# Global engine and session factory
_engine = None
_async_session_maker = None


def init_db() -> None:
    """Initialize the database connection."""
    global _engine, _async_session_maker

    _engine = create_async_engine(
        settings.database.url,
        poolclass=NullPool,  # Better for serverless/lambda
        pool_size=settings.database.pool_size,
        max_overflow=settings.database.max_overflow,
        pool_timeout=settings.database.pool_timeout,
        pool_recycle=settings.database.pool_recycle,
        echo=settings.database.echo,
    )

    _async_session_maker = async_sessionmaker(
        _engine,
        class_=AsyncSession,
        expire_on_commit=False
    )


async def close_db() -> None:
    """Close the database connection."""
    if _engine:
        await _engine.dispose()


@asynccontextmanager
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get a database session."""
    if not _async_session_maker:
        raise RuntimeError("Database not initialized. Call init_db() first.")

    async with _async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_db_session() -> AsyncSession:
    """Get a database session (for dependency injection)."""
    async with get_db() as session:
        yield session
