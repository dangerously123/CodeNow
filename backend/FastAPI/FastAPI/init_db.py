#!/usr/bin/env python3
"""
数据库初始化脚本
自动创建数据库和所有表
"""
import asyncio
import aiomysql
from app.core.config import settings


async def init_database():
    """初始化数据库"""
    # 先连接MySQL服务器（不指定数据库）
    conn = await aiomysql.connect(
        host=settings.DATABASE_HOST,
        port=settings.DATABASE_PORT,
        user=settings.DATABASE_USER,
        password=settings.DATABASE_PASSWORD,
    )
    
    try:
        async with conn.cursor() as cur:
            # 创建数据库
            await cur.execute(f"""
                CREATE DATABASE IF NOT EXISTS {settings.DATABASE_NAME}
                CHARACTER SET utf8mb4
                COLLATE utf8mb4_unicode_ci
            """)
            print(f"✓ 数据库 '{settings.DATABASE_NAME}' 创建成功或已存在")
        
        await conn.commit()
    finally:
        conn.close()
    
    # 连接到新创建的数据库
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
            # 读取并执行SQL文件
            with open('init_database.sql', 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            # 分割SQL语句（按分号分割，但忽略注释）
            statements = []
            current_statement = []
            
            for line in sql_content.split('\n'):
                line = line.strip()
                
                # 跳过注释和空行
                if not line or line.startswith('--') or line.startswith('/*'):
                    continue
                
                current_statement.append(line)
                
                # 如果遇到分号，表示语句结束
                if line.endswith(';'):
                    stmt = ' '.join(current_statement)
                    if stmt.strip():
                        statements.append(stmt)
                    current_statement = []
            
            # 执行每个SQL语句
            for i, stmt in enumerate(statements, 1):
                try:
                    # 跳过 CREATE DATABASE 和 USE 语句
                    if 'CREATE DATABASE' in stmt.upper() or stmt.upper().startswith('USE '):
                        continue
                    
                    await cur.execute(stmt)
                    print(f"✓ 执行SQL语句 {i}/{len(statements)}")
                except aiomysql.Error as e:
                    # 忽略表已存在的错误
                    if 'already exists' in str(e).lower():
                        print(f"✓ 表已存在，跳过: {stmt[:50]}...")
                    else:
                        print(f"✗ 执行失败: {e}")
                        print(f"  SQL: {stmt[:100]}...")
            
            await conn.commit()
            print("\n✓ 数据库初始化完成！")
            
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
            
            print("\n已创建的表:")
            expected_tables = ['users', 'feedbacks', 'feedback_media', 'feedback_comments', 'notifications', 'announcements']
            
            for table in tables:
                table_name = table[0]
                status = "✓" if table_name in expected_tables else "?"
                print(f"  {status} {table_name}")
            
            # 检查缺失的表
            created_tables = {t[0] for t in tables}
            missing = set(expected_tables) - created_tables
            if missing:
                print(f"\n缺失的表: {', '.join(missing)}")
            else:
                print("\n✓ 所有表创建成功！")
                
    finally:
        conn.close()


if __name__ == "__main__":
    print("=" * 50)
    print("数据库初始化工具")
    print("=" * 50)
    print(f"\n数据库配置:")
    print(f"  主机: {settings.DATABASE_HOST}")
    print(f"  端口: {settings.DATABASE_PORT}")
    print(f"  用户: {settings.DATABASE_USER}")
    print(f"  数据库: {settings.DATABASE_NAME}")
    print()
    
    try:
        asyncio.run(init_database())
        asyncio.run(verify_tables())
        print("\n" + "=" * 50)
        print("初始化完成！可以启动应用了。")
        print("=" * 50)
    except Exception as e:
        print(f"\n✗ 初始化失败: {e}")
        print("\n请检查:")
        print("  1. MySQL服务是否已启动")
        print("  2. 数据库配置是否正确")
        print("  3. 用户名和密码是否正确")
