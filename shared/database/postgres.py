"""
Shared PostgreSQL database configuration and session management.

All services use a single PostgreSQL instance with domain-prefixed tables.
Domain prefixes (e.g., auth_, house_, portfolio_) maintain logical separation.
"""

import os
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool

from shared.database.urls import async_database_url

# Any libpq-style DATABASE_URL works (see shared/database/urls.py)
DATABASE_URL = async_database_url()

# Pooled connections by default, checked before use (a managed database may drop idle ones).
# DB_NULL_POOL=1 opens a fresh connection per session instead — the API tests need it, since
# each TestClient runs its own event loop and asyncpg connections can't move between loops.
_POOL = (
    {"poolclass": NullPool}
    if os.getenv("DB_NULL_POOL", "0") == "1"
    else {
        "pool_pre_ping": True,
        "pool_size": int(os.getenv("DB_POOL_SIZE", "5")),
        "max_overflow": int(os.getenv("DB_MAX_OVERFLOW", "10")),
        "pool_recycle": 1800,
    }
)

engine = create_async_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL logging
    **_POOL,
    connect_args={
        "timeout": 30,
        "command_timeout": 30,
        "server_settings": {
            "jit": "off",  # Disable JIT compilation
        },
    },
)

# Async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

# Base class for all SQLAlchemy models
Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession]:
    """
    Dependency for FastAPI to inject database session into route handlers.

    Usage:
        @app.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """
    Create missing tables from the ORM metadata (dev/test convenience).

    In Docker Compose the schema is owned by Alembic (the `migrate` service runs
    `alembic upgrade head` before any API starts) and AUTO_CREATE_SCHEMA=0, so
    this is a no-op there. Mixing both would leave tables Alembic doesn't know
    about and make later migrations fail.
    """
    if os.getenv("AUTO_CREATE_SCHEMA", "1") != "1":
        return
    import shared.models  # noqa: F401 — register every table on Base.metadata

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def dispose_db():
    """Dispose of engine (cleanup on shutdown)."""
    await engine.dispose()
