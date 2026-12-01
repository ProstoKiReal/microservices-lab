from uuid import uuid4

import pytest
from sqlalchemy import select

from notification_service.domain.settings.value_object import NotificationChannel
from notification_service.infrastructure.database.models.settings import SettingsModel
from notification_service.presentation.broker.queues import Topics


@pytest.mark.asyncio
async def test_create_notification_settings_email_success(msg_broker, db_session):
    user_id = uuid4()
    email = "test@test.com"

    await msg_broker.publish(
        {
            "user_id": str(user_id),
            "email": email,
        },
        queue=Topics.USERS_CREATE,
    )

    settings = await db_session.scalar(
        select(SettingsModel).where(SettingsModel.user_id == user_id)
    )

    assert settings is not None
    assert settings.channel is NotificationChannel.EMAIL
    assert settings.email == email
    assert settings.telegram_id is None
    assert settings.notification_enabled is True


@pytest.mark.asyncio
async def test_create_notification_settings_telegram_success(msg_broker, db_session):
    user_id = uuid4()
    telegram_id = 777

    await msg_broker.publish(
        {
            "user_id": str(user_id),
            "notification_channel": "tg",
            "telegram_id": telegram_id,
        },
        queue=Topics.USERS_CREATE,
    )

    settings = await db_session.scalar(
        select(SettingsModel).where(SettingsModel.user_id == user_id)
    )

    assert settings is not None
    assert settings.channel is NotificationChannel.TG
    assert settings.email is None
    assert settings.telegram_id == telegram_id
    assert settings.notification_enabled is True
