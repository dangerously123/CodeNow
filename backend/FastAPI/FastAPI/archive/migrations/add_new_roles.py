import asyncio
import sys
import os

# 添加项目路径到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.models.role import Role

async def add_new_roles():
    """添加总台和后厨角色到数据库"""
    # 创建数据库连接
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=True,
        future=True,
        connect_args={
            "charset": "utf8mb4",
            "use_unicode": True,
        }
    )
    
    async with engine.begin() as conn:
        # 检查角色是否已存在
        session = AsyncSession(bind=conn)
        
        # 查询是否已存在总台角色
        reception_role = await session.scalar(select(Role).where(Role.code == "reception"))
        if not reception_role:
            reception_role = Role(
                name="总台",
                code="reception",
                description="前台接待人员，负责访客登记、咨询服务",
                permissions=["ticket_view", "ticket_assign"],
                is_active=True
            )
            session.add(reception_role)
            print("已添加角色: 总台")
        
        # 查询是否已存在后厨角色
        kitchen_role = await session.scalar(select(Role).where(Role.code == "kitchen"))
        if not kitchen_role:
            kitchen_role = Role(
                name="后厨",
                code="kitchen",
                description="后厨工作人员，负责餐饮制作和食品安全",
                permissions=["ticket_view"],
                is_active=True
            )
            session.add(kitchen_role)
            print("已添加角色: 后厨")
        
        await session.commit()
        print("角色添加完成")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(add_new_roles())