"""
数据库迁移脚本：添加 location_remark 和 household_number 字段到 feedbacks 表
"""

import asyncio
import aiomysql
from app.core.config import settings


async def migrate():
    """执行数据库迁移"""
    # 解析数据库连接信息
    # 格式: mysql+aiomysql://user:password@host:port/dbname
    db_url = settings.DATABASE_URL
    
    # 移除协议前缀
    if "mysql+aiomysql://" in db_url:
        db_url = db_url.replace("mysql+aiomysql://", "")
    elif "mysql://" in db_url:
        db_url = db_url.replace("mysql://", "")
    
    # 解析用户名密码和主机信息
    if "@" in db_url:
        user_pass, host_db = db_url.split("@")
        if ":" in user_pass:
            user, password = user_pass.split(":")
        else:
            user = user_pass
            password = ""
    else:
        user = "root"
        password = ""
        host_db = db_url
    
    # 解析主机和数据库名
    if "/" in host_db:
        host_port, db_name = host_db.split("/")
        if "?" in db_name:
            db_name = db_name.split("?")[0]
    else:
        host_port = host_db
        db_name = "community"
    
    # 解析主机和端口
    if ":" in host_port:
        host, port = host_port.split(":")
        port = int(port)
    else:
        host = host_port
        port = 3306
    
    print(f"连接到数据库: {host}:{port}/{db_name}")
    print(f"用户: {user}")
    
    # 连接数据库
    conn = await aiomysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        db=db_name,
        charset='utf8mb4'
    )
    
    try:
        async with conn.cursor() as cur:
            # 检查字段是否已存在
            await cur.execute("""
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_NAME = 'feedbacks' 
                AND COLUMN_NAME IN ('location_remark', 'household_number')
            """)
            existing_columns = [row[0] for row in await cur.fetchall()]
            print(f"已存在的字段: {existing_columns}")
            
            # 添加 location_remark 字段
            if 'location_remark' not in existing_columns:
                print("添加字段: location_remark")
                await cur.execute("""
                    ALTER TABLE feedbacks 
                    ADD COLUMN location_remark VARCHAR(200) NULL COMMENT '位置补充描述'
                """)
                print("✓ location_remark 字段添加成功")
            else:
                print("✓ location_remark 字段已存在，跳过")
            
            # 添加 household_number 字段
            if 'household_number' not in existing_columns:
                print("添加字段: household_number")
                await cur.execute("""
                    ALTER TABLE feedbacks 
                    ADD COLUMN household_number VARCHAR(50) NULL COMMENT '户号/房间号'
                """)
                print("✓ household_number 字段添加成功")
            else:
                print("✓ household_number 字段已存在，跳过")
            
            await conn.commit()
            print("\n数据库迁移完成！")
            
    except Exception as e:
        print(f"迁移失败: {e}")
        await conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    asyncio.run(migrate())
