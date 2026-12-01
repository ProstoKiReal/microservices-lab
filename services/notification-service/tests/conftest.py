import asyncio
from collections.abc import AsyncIterator, Iterator
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config as AlembicConfig
from sqlalchemy import URL, make_url
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from testcontainers.community.postgres import PostgresContainer

from tests.postgres import PostgresDbManager


@pytest.fixture(scope="session")
def postgres() -> Iterator[PostgresContainer]:
    with PostgresContainer(
        "postgres:17-alpine",
        dbname="template-db",
        driver="asyncpg",
    ) as pg:
        yield pg


@pytest.fixture(scope="session")
def template_db_url(postgres: PostgresContainer) -> str:
    return postgres.get_connection_url()


@pytest.fixture(scope="session")
def alembic_config(pytestconfig: pytest.Config) -> AlembicConfig:
    return AlembicConfig(str(pytestconfig.rootpath / "alembic.ini"))


@pytest.fixture(scope="session")
def _migrated_template(
    template_db_url: str,
    alembic_config: AlembicConfig,
) -> None:
    def migrate(connection: Connection) -> None:
        alembic_config.attributes["connection"] = connection
        command.upgrade(alembic_config, "head")

    async def run() -> None:
        engine = create_async_engine(url=template_db_url, pool_size=1)
        try:
            async with engine.connect() as connection:
                await connection.run_sync(migrate)
        finally:
            await engine.dispose()

    asyncio.run(run())


@pytest.fixture(scope="session")
def template_url(template_db_url: str) -> URL:
    return make_url(template_db_url)


@pytest.fixture(scope="session")
def template_db_name(template_url: URL) -> str:
    database = template_url.database
    assert database is not None
    return database


@pytest.fixture
async def admin_engine(template_url: URL) -> AsyncIterator[AsyncEngine]:
    engine = create_async_engine(
        url=template_url.set(database="postgres"),
        isolation_level="AUTOCOMMIT",
        pool_size=1,
    )
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest.fixture
def db_manager(admin_engine: AsyncEngine) -> PostgresDbManager:
    return PostgresDbManager(admin_engine)


@pytest.fixture
def test_database_name() -> str:
    return f"test-db-{uuid4().hex}"


@pytest.fixture
async def test_database(
    template_db_name: str,
    db_manager: PostgresDbManager,
    test_database_name: str,
    _migrated_template: None,
) -> AsyncIterator[str]:
    await db_manager.create_database(
        test_database_name,
        template=template_db_name,
    )
    try:
        yield test_database_name
    finally:
        await db_manager.drop_database(test_database_name)


@pytest.fixture
def test_postgres_url(
    template_url: URL,
    test_database: str,
) -> str:
    test_url = template_url.set(database=test_database)
    return test_url.render_as_string(hide_password=False)


@pytest.fixture
async def db_engine(test_postgres_url: str) -> AsyncIterator[AsyncEngine]:
    engine = create_async_engine(url=test_postgres_url, pool_size=5)
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest.fixture
def db_session_maker(
    db_engine: AsyncEngine,
) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(
        bind=db_engine,
        expire_on_commit=False,
        autoflush=True,
    )


@pytest.fixture
async def db_session(
    db_session_maker: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    async with db_session_maker() as session:
        yield session
