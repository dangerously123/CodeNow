#!/usr/bin/env python3
"""
创建管理员用户脚本
用于创建或更新管理员账号
"""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.database import get_db, init_db
from app.models.user import User
from app.core.security import get_password_hash


async def create_admin_user():
    """创建管理员用户"""
    # 初始化数据库
    await init_db()
    
    # 获取数据库会话
    async for db in get_db():
        try:
            # 检查用户19是否存在
            user = await db.get(User, 19)
            
            if user:
                print(f"用户ID 19 已存在，更新信息...")
                user.role = 'admin'
                user.status = 'active'
                user.is_active = True
                if not user.password_hash:
                    user.password_hash = get_password_hash("admin123")
            else:
                # 创建新的管理员用户
                print(f"创建管理员用户ID 19...")
                user = User(
                    id=19,
                    username='admin',
                    password_hash=get_password_hash("admin123"),
                    nickname='系统管理员',
                    phone='13800138019',
                    role='admin',
                    status='active',
                    is_active=True,
                    binding_completed=True,
                    is_first_login=False
                )
                db.add(user)
            
            await db.commit()
            await db.refresh(user)
            print(f"✓ 管理员用户创建/更新成功")
            print(f"  用户ID: {user.id}")
            print(f"  用户名: {user.username}")
            print(f"  角色: {user.role}")
            print(f"  状态: {user.status}")
            print(f"  活跃: {user.is_active}")
            
        except Exception as e:
            print(f"✗ 创建管理员用户失败: {e}")
            await db.rollback()


if __name__ == "__main__":
    print("=" * 50)
    print("创建管理员用户")
    print("=" * 50)
    print()
    
    try:
        asyncio.run(create_admin_user())
        print("\n" + "=" * 50)
        print("操作完成！")
        print("=" * 50)
    except Exception as e:
        print(f"\n✗ 执行失败: {e}")
