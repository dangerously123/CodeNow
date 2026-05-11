import asyncio
from app.db.database import engine
from app.models.feedback import FeedbackCategory

async def check_tables():
    # 使用engine直接创建表
    async with engine.begin() as conn:
        await conn.run_sync(lambda conn: FeedbackCategory.__table__.create(conn, checkfirst=True))
    print('FeedbackCategory table checked/created')

if __name__ == "__main__":
    asyncio.run(check_tables())