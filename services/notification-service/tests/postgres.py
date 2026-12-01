from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine


class PostgresDbManager:
    def __init__(self, engine: AsyncEngine) -> None:
        self._engine = engine

    async def create_database(
        self,
        database: str,
        template: str = "template1",
    ) -> None:
        async with self._engine.connect() as connection:
            await connection.execute(
                text(
                    f'CREATE DATABASE "{database}" '
                    f"ENCODING 'utf8' TEMPLATE \"{template}\""
                )
            )

    async def drop_database(self, database: str) -> None:
        async with self._engine.connect() as connection:
            await connection.execute(text(f'DROP DATABASE "{database}"'))
