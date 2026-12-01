from functools import lru_cache

from notification_service.setup.config.rabbitmq import RabbitMQConfig
from notification_service.setup.config.db import DBConfig
from notification_service.setup.config.app import AppConfig
from notification_service.setup.config.alchemy import AlchemyConfig


class Config:
    def __init__(self) -> None:
        self.rabbitmq = RabbitMQConfig()
        self.db = DBConfig()
        self.app = AppConfig()
        self.alchemy = AlchemyConfig()


@lru_cache(maxsize=1)
def get_config() -> Config:
    return Config()
