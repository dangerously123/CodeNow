import asyncio
from app.db.database import engine
import sqlalchemy as sa

async def check_db():
    # 检查数据库表结构
    print('Checking database tables...')

    async with engine.connect() as conn:
        # 检查dishes表
        try:
            result = await conn.execute(sa.text('DESCRIBE dishes'))
            print('Dishes table structure:')
            for row in result:
                print(row)
        except Exception as e:
            print(f'Error checking dishes table: {e}')
        
        # 检查dish_categories表
        try:
            result = await conn.execute(sa.text('DESCRIBE dish_categories'))
            print('\nDish categories table structure:')
            for row in result:
                print(row)
        except Exception as e:
            print(f'Error checking dish_categories table: {e}')
        
        # 检查是否存在菜品数据
        try:
            result = await conn.execute(sa.text('SELECT COUNT(*) FROM dishes'))
            count = result.scalar()
            print(f'\nNumber of dishes: {count}')
        except Exception as e:
            print(f'Error counting dishes: {e}')

if __name__ == '__main__':
    asyncio.run(check_db())
