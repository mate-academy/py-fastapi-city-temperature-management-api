from .database import AsyncSessionLocal
from sqlalchemy.ext.asyncio import AsyncSession


async def get_db() -> AsyncSession:
    """
    A dependency for obtaining a database session.
    FastAPI will automatically call this function, pass the session to the endpoint,
    and close the session once the request is complete (thanks to `yield`).
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
