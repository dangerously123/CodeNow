import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text

DATABASE_URL = "mysql+pymysql://root:root@localhost/community_service"

engine = create_engine(DATABASE_URL)

def create_venue_types_table():
    try:
        with engine.connect() as conn:
            # 创建表
            create_table_sql = """
            CREATE TABLE IF NOT EXISTS venue_types (
                id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
                type_code VARCHAR(50) UNIQUE NOT NULL COMMENT '场景类型代码',
                name VARCHAR(100) NOT NULL COMMENT '场景名称',
                icon VARCHAR(10) DEFAULT '🏠' COMMENT '图标emoji',
                description TEXT COMMENT '场景描述',
                time_interval INT DEFAULT 60 COMMENT '时间间隔（分钟）',
                start_hour DECIMAL(4,1) DEFAULT 9.0 COMMENT '开始时间',
                end_hour DECIMAL(4,1) DEFAULT 21.0 COMMENT '结束时间',
                capacity INT DEFAULT 1 COMMENT '容纳人数',
                is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                updated_at DATETIME ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='场景类型表';
            """
            conn.execute(text(create_table_sql))
            
            # 插入初始数据
            initial_data = [
                {"type_code": "pingpong", "name": "乒乓球场", "icon": "🏓", "description": "室内乒乓球场地", "time_interval": 60, "start_hour": 9.0, "end_hour": 21.0, "capacity": 4},
                {"type_code": "badminton", "name": "羽毛球场", "icon": "🏸", "description": "室内羽毛球场地", "time_interval": 60, "start_hour": 9.0, "end_hour": 21.0, "capacity": 2},
                {"type_code": "barber", "name": "理发店", "icon": "💈", "description": "专业理发服务", "time_interval": 30, "start_hour": 9.0, "end_hour": 21.0, "capacity": 3}
            ]
            
            for data in initial_data:
                check_sql = text("SELECT COUNT(*) FROM venue_types WHERE type_code = :type_code")
                result = conn.execute(check_sql, {"type_code": data["type_code"]})
                count = result.scalar()
                
                if count == 0:
                    insert_sql = text("""
                    INSERT INTO venue_types (type_code, name, icon, description, time_interval, start_hour, end_hour, capacity)
                    VALUES (:type_code, :name, :icon, :description, :time_interval, :start_hour, :end_hour, :capacity)
                    """)
                    conn.execute(insert_sql, data)
                    print(f"插入场景: {data['name']}")
                else:
                    print(f"场景已存在: {data['name']}")
            
            conn.commit()
            print("venue_types 表创建完成！")
            
    except Exception as e:
        print(f"创建表失败: {e}")

if __name__ == "__main__":
    create_venue_types_table()