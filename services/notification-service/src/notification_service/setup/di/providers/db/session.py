from typing import AsyncGenerator

from dishka import Provider, provide, Scope
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from notification_service.infrastructure.database.database import (
    create_async_engine,
    create_async_sessionmaker,
)
from notification_service.setup.config import get_config


class DBEngineProvider(Provider):
    scope = Scope.APP

    @provide
    async def get_engine(self) -> AsyncGenerator[AsyncEngine, None]:
        cfg = get_config()
        engine = create_async_engine(
            url=cfg.db.URL,
            pool_size=cfg.alchemy.POOL_SIZE,
        )
        yield engine
        await engine.dispose()

    @provide
    def get_session_maker(self, engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
        cfg = get_config()
        return create_async_sessionmaker(
            engine=engine,
            expire_on_commit=cfg.alchemy.EXPIRE_ON_COMMIT,
            autoflush=cfg.alchemy.AUTOFLUSH,
        )


class DBSessionProvider(Provider):
    scope = Scope.REQUEST

    @provide
    async def get_db_session(self, session_maker: async_sessionmaker[AsyncSession]) -> AsyncGenerator[AsyncSession, None]:
        async with session_maker() as session:
            yield session
