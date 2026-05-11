import asyncio
from sqlalchemy import text
from app.db.database import engine

# 默认分类数据
default_categories = [
    ("水电维修", "repair", "水管、电路等维修服务"),
    ("公共卫生", "sanitation", "公共区域卫生问题"),
    ("安全隐患", "safety", "安全隐患问题"),
    ("道路安全", "road_safety", "道路安全问题"),
    ("绿化养护", "greening", "绿化养护问题"),
    ("设备故障", "equipment", "设备故障问题"),
    ("噪音扰民", "noise", "噪音扰民问题"),
    ("其他", "other", "其他问题")
]

async def seed_categories():
    # 使用text()函数来执行原始SQL语句
    async with engine.begin() as conn:
        # 首先创建表
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS feedback_categories (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                code VARCHAR(255) NOT NULL UNIQUE,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        ""