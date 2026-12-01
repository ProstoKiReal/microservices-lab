from collections.abc import AsyncIterator

from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker


class TestDBProvider(Provider):
    scope = Scope.APP

    def __init__(
        self,
        engine: AsyncEngine,
        session_maker: async_sessionmaker[AsyncSession],
    ) -> None:
        super().__init__()
        self._engine = engine
        self._session_maker = session_maker

    @provide
    def get_engine(self) -> AsyncEngine:
        return self._engine

    @provide
    def get_session_maker(self) -> async_sessionmaker[AsyncSession]:
        return self._session_maker


class TestSessionProvider(Provider):
    scope = Scope.REQUEST

    @provide
    async def get_session(
        self,
        session_maker: async_sessionmaker[AsyncSession],
    ) -> AsyncIterator[AsyncSession]:
        async with session_maker() as session:
            yield session
