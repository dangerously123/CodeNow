import asyncio
from app.db.database import engine, get_db
from app.models.feedback import FeedbackCategory

# 默认分类数据
default_categories = [
    {"name": "水电维修", "code": "repair", "description": "水管、电路等维修服务"},
    {"name": "公共卫生", "code": "sanitation", "description": "公共区域卫生问题"},
    {"name": "安全隐患", "code": "safety", "description": "安全隐患问题"},
    {"name": "道路安全", "code": "road_safety", "description": "道路安全问题"},
    {"name": "绿化养护", "code": "greening", "description": "绿化养护问题"},
    {"name": "设备故障", "code": "equipment", "description": "设备故障问题"},
    {"name": "噪音扰民", "code": "noise", "description": "噪音扰民问题"},
    {"name": "其他", "code": "other", "description": "其他问题"}
]

async def check_and_seed_categories():
    # 首先创建表
    async with engine.begin() as conn:
        await conn.run_sync(lambda conn: FeedbackCategory.__table__.create(conn, checkfirst=True))
    
    # 然后检查并插入数据
    db = await anext(get_db())
    try:
        # 检查是否已经有数据
        result = await db.execute(FeedbackCategory.__table__.select())
        existing_categories = result.scalars().all()
        
        print(f'当前数据库中的分类数量: {len(existing_categories)}')
        for cat in existing_categories:
            print(f'ID: {cat.id}, Name: {cat.name}, Code: {cat.code}')
        
        # 如果数据不足，插入默认分类
        if len(existing_categories) < len(default_categories):
            print('\n开始插入默认分类数据...')
            for category_data in default_categories:
                # 检查是否已存在
                exists = False
                for existing in existing_categories:
                    if existing.code == category_data['code']:
                        exists = True
                        break
                
                if not exists:
                    category = FeedbackCategory(**category_data)
                    db.add(category)
                    print(f'插入分类: {category_data["name"]}')
            
            await db.commit()
            print('\n默认分类数据已插入')
        else:
            print('\n数据库中已有足够的分类数据，跳过插入')
    finally:
        await db.close()

if __name__ == "__main__":
    asyncio.run(check_and_seed_categories())