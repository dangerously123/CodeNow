#!/usr/bin/env python3
"""
批量添加用户到白名单
"""
import asyncio
import aiomysql
from app.core.config import settings


async def add_users_to_whitelist(user_ids, created_by=1):
    """批量添加用户到白名单"""
    conn = await aiomysql.connect(
        host=settings.DATABASE_HOST,
        port=settings.DATABASE_PORT,
        user=settings.DATABASE_USER,
        password=settings.DATABASE_PASSWORD,
        db=settings.DATABASE_NAME,
        charset='utf8mb4'
    )
    
    try:
        async with conn.cursor() as cur:
            added_count = 0
            skipped_count = 0
            
            for user_id in user_ids:
                try:
                    await cur.execute(
                        "INSERT IGNORE INTO whitelist (user_id, created_by) VALUES (%s, %s)",
                        (user_id, created_by)
                    )
                    
                    if cur.lastrowid:
                        print(f"✓ 用户ID {user_id} 已添加到白名单")
                        added_count += 1
                    else:
                        print(f"✓ 用户ID {user_id} 已在白名单中，跳过")
                        skipped_count += 1
                        
                except aiomysql.Error as e:
                    print(f"✗ 用户ID {user_id} 添加失败: {e}")
            
            await conn.commit()
            
            print("\n" + "=" * 50)
            print(f"批量添加完成！")
            print(f"  成功添加: {added_count} 个用户")
            print(f"  已存在跳过: {skipped_count} 个用户")
            print("=" * 50)
            
    finally:
        conn.close()


async def get_current_whitelist():
    """获取当前白名单用户"""
    conn = await aiomysql.connect(
        host=settings.DATABASE_HOST,
        port=settings.DATABASE_PORT,
        user=settings.DATABASE_USER,
        password=settings.DATABASE_PASSWORD,
        db=settings.DATABASE_NAME,
        charset='utf8mb4'
    )
    
    try:
        async with conn.cursor() as cur:
            await cur.execute("SELECT w.user_id, u.nickname, u.role FROM whitelist w JOIN users u ON w.user_id = u.id")
            whitelist_users = await cur.fetchall()
            
            print("当前白名单用户:")
            print("-" * 50)
            for user in whitelist_users:
                print(f"  ID: {user[0]}, 昵称: {user[1]}, 角色: {user[2]}")
            print(f"  总计: {len(whitelist_users)} 人")
            
            return [user[0] for user in whitelist_users]
            
    finally:
        conn.close()


if __name__ == "__main__":
    print("=" * 50)
    print("批量添加用户到白名单")
    print("=" * 50)
    print()
    
    # 选择要添加到白名单的用户ID列表
    # 这里包含所有工作人员和管理员
    user_ids_to_add = [19, 20, 24, 25, 26]  # admin, 管理员, 维修, 餐厅, 场馆
    
    print("准备添加以下用户到白名单:")
    print(f"  用户ID列表: {user_ids_to_add}")
    print()
    
    # 获取当前白名单
    print("1. 当前白名单:")
    asyncio.run(get_current_whitelist())
    print()
    
    # 批量添加
    print("2. 开始批量添加...")
    asyncio.run(add_users_to_whitelist(user_ids_to_add, created_by=19))
    print()
    
    # 再次查看白名单
    print("3. 添加后的白名单:")
    asyncio.run(get_current_whitelist())