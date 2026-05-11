import asyncio
from app.db.database import engine, Base
from app.models.reservation import Reservation


async def create_tables():
    async with engine.begin() as conn:
        # 创建所有表（包括预约表）
        await conn.run_sync(Base.metadata.create_all)
    print("预约表创建成功！")


if __name__ == "__main__":
    asyncio.run(create_tables())
