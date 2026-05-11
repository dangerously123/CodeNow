#!/usr/bin/env python3
"""
创建白名单相关数据库表
"""
import asyncio
import aiomysql
from app.core.config import settings


async def create_whitelist_tables():
    """创建白名单表和系统配置表"""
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
            with open('create_whitelist_tables.sql', 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            statements = []
            current_statement = []
            
            for line in sql_content.split('\n'):
                line = line.strip()
                
                if not line or line.startswith('--'):
                    continue
                
                current_statement.append(line)
                
                if line.endswith(';'):
                    stmt = ' '.join(current_statement)
                    if stmt.strip():
                        statements.append(stmt)
                    current_statement = []
            
            for i, stmt in enumerate(statements, 1):
                try:
                    await cur.execute(stmt)
                    print(f"✓ 执行SQL语句 {i}/{len(statements)}")
                except aiomysql.Error as e:
                    if 'already exists' in str(e).lower():
                        print(f"✓ 表/字段已存在，跳过")
                    elif 'Duplicate entry' in str(e):
                        print(f"✓ 配置已存在，跳过")
                    else:
                        print(f"✗ 执行失败: {e}")
                        print(f"  SQL: {stmt[:100]}...")
            
            await conn.commit()
            print("\n✓ 白名单表创建完成！")
            
    finally:
        conn.close()


async def verify_tables():
    """验证表是否创建成功"""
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
            await cur.execute("SHOW TABLES")
            tables = await cur.fetchall()
            table_names = {t[0] for t in tables}
            
            print("\n已创建的表:")
            for table in tables:
                print(f"  ✓ {table[0]}")
            
            expected_tables = ['whitelist', 'system_settings']
            missing = [t for t in expected_tables if t not in table_names]
            
            if missing:
                print(f"\n缺失的表: {', '.join(missing)}")
            else:
                print("\n✓ 所有表创建成功！")
                
            await cur.execute("DESCRIBE announcements")
            columns = await cur.fetchall()
            column_names = [col[0] for col in columns]
            
            if 'whitelist_only' in column_names:
                print("✓ announcements表已包含whitelist_only字段")
            else:
                print("✗ announcements表缺少whitelist_only字段")
                
    finally:
        conn.close()


if __name__ == "__main__":
    print("=" * 50)
    print("创建白名单相关表")
    print("=" * 50)
    print(f"\n数据库配置:")
    print(f"  主机: {settings.DATABASE_HOST}")
    print(f"  端口: {settings.DATABASE_PORT}")
    print(f"  用户: {settings.DATABASE_USER}")
    print(f"  数据库: {settings.DATABASE_NAME}")
    print()
    
    try:
        asyncio.run(create_whitelist_tables())
        asyncio.run(verify_tables())
        print("\n" + "=" * 50)
        print("创建完成！")
        print("=" * 50)
    except Exception as e:
        print(f"\n✗ 创建失败: {e}")
        import traceback
        traceback.print_exc()