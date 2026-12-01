from collections.abc import AsyncIterator

import pytest
from dishka import AsyncContainer, Provider, make_async_container
from dishka_faststream import setup_dishka
from faststream.rabbit import RabbitBroker, TestRabbitBroker
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from notification_service.infrastructure.broker.broker import create_rabbitmq_broker
from notification_service.presentation.broker.routers import settings_router
from notification_service.setup.di.providers.db.inbox import InboxProvider
from notification_service.setup.di.providers.db.repositories import RepositoryProvider
from notification_service.setup.di.providers.db.tx_manager import TXMangerProvider
from notification_service.setup.di.providers.handlers import HandlerProvider
from tests.integrations.db_providers import TestDBProvider, TestSessionProvider


@pytest.fixture
def broker() -> RabbitBroker:
    return create_rabbitmq_broker("amqp://guest:guest@localhost/")


@pytest.fixture
def dishka_providers(
    db_engine: AsyncEngine,
    db_session_maker: async_sessionmaker[AsyncSession],
) -> list[Provider]:
    return [
        TestDBProvider(db_engine, db_session_maker),
        TestSessionProvider(),
        InboxProvider(),
        RepositoryProvider(),
        TXMangerProvider(),
        HandlerProvider(),
    ]


@pytest.fixture
async def dishka_container(
    dishka_providers: list[Provider],
) -> AsyncIterator[AsyncContainer]:
    container = make_async_container(*dishka_providers)
    try:
        yield container
    finally:
        await container.close()


@pytest.fixture
def broker_with_dishka(
    broker: RabbitBroker,
    dishka_container: AsyncContainer,
) -> RabbitBroker:
    setup_dishka(
        broker=broker,
        container=dishka_container,
        auto_inject=True,
    )
    return broker


@pytest.fixture
def broker_with_routers(broker_with_dishka: RabbitBroker) -> RabbitBroker:
    broker_with_dishka.include_routers(settings_router)
    return broker_with_dishka


@pytest.fixture
async def msg_broker(
    broker_with_routers: RabbitBroker,
) -> AsyncIterator[RabbitBroker]:
    async with TestRabbitBroker(broker_with_routers) as test_broker:
        yield test_broker
