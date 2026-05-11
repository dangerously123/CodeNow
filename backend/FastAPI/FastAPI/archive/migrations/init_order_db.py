#!/usr/bin/env python3
"""
工单系统数据库初始化脚本
创建数据库和所有表结构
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
            # 创建用户表
            await cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    openid VARCHAR(100) UNIQUE,
                    unionid VARCHAR(100) UNIQUE,
                    username VARCHAR(50) UNIQUE,
                    password_hash VARCHAR(255),
                    nickname VARCHAR(100),
                    avatar_url VARCHAR(500),
                    phone VARCHAR(20) UNIQUE,
                    email VARCHAR(100) UNIQUE,
                    house_number VARCHAR(50),
                    employee_number VARCHAR(50),
                    building VARCHAR(50),
                    unit VARCHAR(20),
                    room VARCHAR(20),
                    role ENUM('resident', 'staff', 'manager', 'admin') NOT NULL DEFAULT 'resident',
                    status ENUM('active', 'inactive', 'suspended') NOT NULL DEFAULT 'inactive',
                    is_first_login BOOLEAN DEFAULT TRUE,
                    binding_completed BOOLEAN DEFAULT FALSE,
                    subscribe_notifications BOOLEAN DEFAULT TRUE,
                    is_active BOOLEAN NOT NULL DEFAULT TRUE,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    last_login_at DATETIME,
                    INDEX idx_openid (openid),
                    INDEX idx_username (username),
                    INDEX idx_phone (phone)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)
            print("✓ 用户表创建成功")
            
            # 创建工单表
            await cur.execute("""
                CREATE TABLE IF NOT EXISTS work_orders (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    title VARCHAR(200) NOT NULL,
                    description TEXT NOT NULL,
                    reporter_id INT NOT NULL,
                    assigned_to INT,
                    status ENUM('SUBMITTED', 'ASSIGNED', 'PROCESSING', 'PENDING_AUDIT', 'COMPLETED', 'REJECTED') NOT NULL DEFAULT 'SUBMITTED',
                    images JSON,
                    reject_reason TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (reporter_id) REFERENCES users(id),
                    FOREIGN KEY (assigned_to) REFERENCES users(id),
                    INDEX idx_reporter_id (reporter_id),
                    INDEX idx_assigned_to (assigned_to),
                    INDEX idx_status (status)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)
            print("✓ 工单表创建成功")
            
            # 创建评论表
            await cur.execute("""
                CREATE TABLE IF NOT EXISTS comments (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    order_id INT NOT NULL,
                    sender_id INT NOT NULL,
                    content TEXT NOT NULL,
                    images JSON,
                    type ENUM('USER_MSG', 'SYSTEM_NOTICE') NOT NULL DEFAULT 'USER_MSG',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (order_id) REFERENCES work_orders(id),
                    FOREIGN KEY (sender_id) REFERENCES users(id),
                    INDEX idx_order_id (order_id),
                    INDEX idx_sender_id (sender_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)
            print("✓ 评论表创建成功")
            
            # 创建评价表
            await cur.execute("""
                CREATE TABLE IF NOT EXISTS reviews (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    order_id INT NOT NULL UNIQUE,
                    rating INT NOT NULL,
                    comment TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (order_id) REFERENCES work_orders(id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)
            print("✓ 评价表创建成功")
            
            # 创建测试用户
            # 检查是否已有测试用户
            await cur.execute("SELECT COUNT(*) FROM users")
            count = await cur.fetchone()
            if count[0] == 0:
                # 创建测试用户
                await cur.execute("""
                    INSERT INTO users (username, password_hash, email, role, is_active, status) VALUES
                    ('user1', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'user1@example.com', 'resident', TRUE, 'active'),
                    ('staff1', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'staff1@example.com', 'staff', TRUE, 'active'),
                    ('manager1', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'manager1@example.com', 'manager', TRUE, 'active')
                """)
                print("✓ 测试用户创建成功")
            
            await conn.commit()
            print("\n✓ 数据库初始化完成！")
            
    finally:
        conn.close()


if __name__ == "__main__":
    print("=" * 50)
    print("工单系统数据库初始化")
    print("=" * 50)
    print(f"\n数据库配置:")
    print(f"  主机: {settings.DATABASE_HOST}")
    print(f"  端口: {settings.DATABASE_PORT}")
    print(f"  用户: {settings.DATABASE_USER}")
    print(f"  数据库: {settings.DATABASE_NAME}")
    print()
    
    try:
        asyncio.run(init_database())
        print("\n" + "=" * 50)
        print("初始化完成！可以启动应用了。")
        print("测试账号:")
        print("  普通用户: user1 / password")
        print("  工作人员: staff1 / password")
        print("  管理员: manager1 / password")
        print("=" * 50)
    except Exception as e:
        print(f"\n✗ 初始化失败: {e}")
        print("\n请检查:")
        print("  1. MySQL服务是否已启动")
        print("  2. 数据库配置是否正确")
        print("  3. 用户名和密码是否正确")
