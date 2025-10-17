"""
Database connection management with connection pooling
"""
import asyncpg
from typing import Optional
from .config import settings


class DatabaseManager:
    """Manages database connections with connection pooling"""

    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self):
        """Create connection pool"""
        if self.pool is None:
            self.pool = await asyncpg.create_pool(
                host=settings.RECEITA_DB_HOST,
                port=settings.RECEITA_DB_PORT,
                database=settings.RECEITA_DB_NAME,
                user=settings.RECEITA_DB_USER,
                password=settings.RECEITA_DB_PASSWORD,
                min_size=settings.DB_POOL_MIN_SIZE,
                max_size=settings.DB_POOL_MAX_SIZE,
            )

    async def disconnect(self):
        """Close connection pool"""
        if self.pool is not None:
            await self.pool.close()
            self.pool = None

    async def get_connection(self) -> asyncpg.Connection:
        """Get a connection from the pool"""
        if self.pool is None:
            await self.connect()
        return await self.pool.acquire()

    async def release_connection(self, connection: asyncpg.Connection):
        """Release connection back to the pool"""
        if self.pool is not None:
            await self.pool.release(connection)


# Global database manager instance
db_manager = DatabaseManager()
