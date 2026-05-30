import asyncio
from app.core.database import engine, Base
from app.models.orm_models import *


async def reset():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()
    print("DB reset OK")


if __name__ == "__main__":
    asyncio.run(reset())
