import asyncio
from app.db.database import engine
import sqlalchemy as sa

async def fix_dishes_table():
    """直接修复dishes表结构"""
    print('Fixing dishes table structure...')
    
    async with engine.begin() as conn:
        # 先删除依赖的表
        try:
            await conn.execute(sa.text('DROP TABLE IF EXISTS price_history'))
            await conn.execute(sa.text('DROP TABLE IF EXISTS order_items'))
            await conn.execute(sa.text('DROP TABLE IF EXISTS restaurant_orders'))
            await conn.execute(sa.text('DROP TABLE IF EXISTS cart_items'))
            print('Dropped dependent tables')
        except Exception as e:
            print(f'Error dropping dependent tables: {e}')
        
        # 删除旧的dishes表
        try:
            await conn.execute(sa.text('DROP TABLE IF EXISTS dishes'))
            print('Dropped old dishes table')
        except Exception as e:
            print(f'Error dropping dishes table: {e}')
        
        # 创建新的dishes表
        try:
            await conn.execute(sa.text('''
                CREATE TABLE dishes (
                    id INTEGER NOT NULL AUTO_INCREMENT,
                    name VARCHAR(200) NOT NULL,
                    description TEXT,
                    price FLOAT NOT NULL,
                    category_id INTEGER NOT NULL,
                    status ENUM('PUBLISHED', 'UNPUBLISHED') NOT NULL DEFAULT 'PUBLISHED',
                    image VARCHAR(255),
                    images JSON,
                    sales INTEGER NOT NULL DEFAULT 0,
                    stock INTEGER NOT NULL DEFAULT 0,
                    specifications JSON,
                    created_at DATETIME DEFAULT (now()),
                    updated_at DATETIME,
                    PRIMARY KEY (id),
                    FOREIGN KEY(category_id) REFERENCES dish_categories (id)
                )
            '''))
            print('Created new dishes table with correct structure')
        except Exception as e:
            print(f'Error creating dishes table: {e}')
        
        # 重新创建依赖的表
        try:
            await conn.execute(sa.text('''
                CREATE TABLE restaurant_orders (
                    id INTEGER NOT NULL AUTO_INCREMENT,
                    order_no VARCHAR(50) NOT NULL,
                    user_id INTEGER NOT NULL,
                    total_price FLOAT NOT NULL,
                    status ENUM('PENDING', 'ACCEPTED', 'PREPARING', 'DELIVERING', 'COMPLETED', 'CANCELLED') NOT NULL DEFAULT 'PENDING',
                    address VARCHAR(255) NOT NULL,
                    remark TEXT,
                    created_at DATETIME DEFAULT (now()),
                    updated_at DATETIME,
                    PRIMARY KEY (id),
                    UNIQUE (order_no),
                    FOREIGN KEY(user_id) REFERENCES users (id)
                )
            '''))
            
            await conn.execute(sa.text('''
                CREATE TABLE order_items (
                    id INTEGER NOT NULL AUTO_INCREMENT,
                    order_id INTEGER NOT NULL,
                    dish_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    price FLOAT NOT NULL,
                    specification JSON,
                    created_at DATETIME DEFAULT (now()),
                    PRIMARY KEY (id),
                    FOREIGN KEY(order_id) REFERENCES restaurant_orders (id),
                    FOREIGN KEY(dish_id) REFERENCES dishes (id)
                )
            '''))
            
            await conn.execute(sa.text('''
                CREATE TABLE price_history (
                    id INTEGER NOT NULL AUTO_INCREMENT,
                    dish_id INTEGER NOT NULL,
                    old_price FLOAT NOT NULL,
                    new_price FLOAT NOT NULL,
                    operator_id INTEGER NOT NULL,
                    created_at DATETIME DEFAULT (now()),
                    PRIMARY KEY (id),
                    FOREIGN KEY(dish_id) REFERENCES dishes (id),
                    FOREIGN KEY(operator_id) REFERENCES users (id)
                )
            '''))
            print('Created dependent tables')
        except Exception as e:
            print(f'Error creating dependent tables: {e}')
    
    print('Dishes table fix completed')

if __name__ == '__main__':
    asyncio.run(fix_dishes_table())
