import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text

DATABASE_URL = "mysql+pymysql://root:root@localhost/community_service"

engine = create_engine(DATABASE_URL)

def create_venue_staff_table():
    try:
        with engine.connect() as conn:
            create_table_sql = """
            CREATE TABLE IF NOT EXISTS venue_staff (
                id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
                name VARCHAR(100) NOT NULL COMMENT '姓名',
                phone VARCHAR(20) NOT NULL COMMENT '联系电话',
                venue_type VARCHAR(50) COMMENT '所属场馆类型代码',
                status VARCHAR(20) DEFAULT 'active' COMMENT '状态：active-在职，inactive-离职',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                updated_at DATETIME ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='场馆工作人员表';
            """
            conn.execute(text(create_table_sql))
            conn.commit()
            print("venue_staff 表创建完成！")
            
    except Exception as e:
        print(f"创建表失败: {e}")

if __name__ == "__main__":
    create_venue_staff_table()