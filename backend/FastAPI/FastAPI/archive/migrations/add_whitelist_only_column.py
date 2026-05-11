#!/usr/bin/env python3
"""
为announcements表添加whitelist_only字段
"""
import asyncio
import aiomysql
from app.core.config import settings


async def add_whitelist_only_column():
    """添加whitelist_only字段"""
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
            await cur.execute("DESCRIBE announcements")
            columns = await cur.fetchall()
            column_names = [col[0] for col in columns]
            
            if 'whitelist_only' in column_names:
                print("✓ whitelist_only字段已存在，无需添加")
                return
            
            sql = """
                ALTER TABLE `announcements` 
                ADD COLUMN `whitelist_only` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否仅白名单用户可见' AFTER `is_top`
            """
            
            await cur.execute(sql)
            await conn.commit()
            print("✓ whitelist_only字段添加成功")
            
    except aiomysql.Error as e:
        print(f"✗ 添加失败: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    print("=" * 50)
    print("为announcements表添加whitelist_only字段")
    print("=" * 50)
    print()
    
    try:
        asyncio.run(add_whitelist_only_column())
        print("\n" + "=" * 50)
        print("操作完成！")
        print("=" * 50)
    except Exception as e:
        print(f"\n✗ 操作失败: {e}")
        import traceback
        traceback.print_exc()