from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession
)

from app.settings import Settings

engine = create_async_engine(Settings().DATABASE_URL)

async def get_session():
    async with AsyncSession(engine) as session:
        yield session
