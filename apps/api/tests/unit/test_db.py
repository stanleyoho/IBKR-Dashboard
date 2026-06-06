import asyncio
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base
from app.db.session import create_engine, get_session


def test_base_metadata_is_available() -> None:
    assert Base.metadata is not None


def test_create_engine_uses_configured_database_url() -> None:
    engine = create_engine()

    try:
        assert str(engine.url).startswith("postgresql+asyncpg://")
    finally:
        asyncio.run(engine.dispose())


def test_get_session_yields_async_session() -> None:
    async def collect_session() -> None:
        session_generator: AsyncGenerator[AsyncSession, None] = get_session()
        session = await anext(session_generator)

        try:
            assert isinstance(session, AsyncSession)
        finally:
            await session_generator.aclose()

    asyncio.run(collect_session())
