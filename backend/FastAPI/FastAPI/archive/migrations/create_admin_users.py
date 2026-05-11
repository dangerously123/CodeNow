import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.models.user import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def create_users():
    """创建管理员、总台、后厨三个账号"""
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=True,
        future=True,
        connect_args={
            "charset": "utf8mb4",
            "use_unicode": True,
        }
    )
    
    # 用户配置
    users_to_create = [
        {
            "username": "admin",
            "nickname": "管理员",
            "role": "admin",
            "password": "Admin123!",
            "phone": "13800138001",
            "email": "admin@example.com",
            "description": "系统管理员，拥有最高权限"
        },
        {
            "username": "reception",
            "nickname": "总台",
            "role": "reception",
            "password": "Reception123!",
            "phone": "13800138002",
            "email": "reception@example.com",
            "description": "前台接待人员"
        },
        {
            "username": "kitchen",
            "nickname": "后厨",
            "role": "kitchen",
            "password": "Kitchen123!",
            "phone": "13800138003",
            "email": "kitchen@example.com",
            "description": "后厨工作人员"
        }
    ]
    
    async with engine.begin() as conn:
        session = AsyncSession(bind=conn)
        
        for user_data in users_to_create:
            # 检查用户是否已存在
            existing_user = await session.scalar(
                select(User).where(User.username == user_data["username"])
            )
            
            if existing_user:
                print(f"✓ 用户 '{user_data['username']}' 已存在，跳过创建")
                continue
            
            # 创建新用户
            hashed_password = pwd_context.hash(user_data["password"])
            new_user = User(
                username=user_data["username"],
                nickname=user_data["nickname"],
                role=user_data["role"],
                password_hash=hashed_password,
                phone=user_data["phone"],
                email=user_data["email"],
                is_active=True
            )
            
            session.add(new_user)
            print(f"✓ 创建用户 '{user_data['username']}' 成功")
        
        await session.commit()
        print("\n所有用户创建完成！")
    
    await engine.dispose()

if __name__ == "__main__":
    print("=" * 60)
    print("创建管理员、总台、后厨账号")
    print("=" * 60)
    print()
    
    try:
        asyncio.run(create_users())
        print("\n" + "=" * 60)
        print("创建的账号信息：")
        print("=" * 60)
        print("管理员:")
        print("  用户名: admin")
        print("  密码: Admin123!")
        print("  角色: 管理员")
        print()
        print("总台:")
        print("  用户名: reception")
        print("  密码: Reception123!")
        print("  角色: 总台")
        print()
        print("后厨:")
        print("  用户名: kitchen")
        print("  密码: Kitchen123!")
        print("  角色: 后厨")
        print("=" * 60)
    except Exception as e:
        print(f"\n✗ 操作失败: {e}")
        import traceback
        traceback.print_exc()