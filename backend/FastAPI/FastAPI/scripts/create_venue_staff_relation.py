import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text

DATABASE_URL = "mysql+pymysql://root:root@localhost/community_service"

engine = create_engine(DATABASE_URL)

def create_venue_staff_relation_table():
    try:
        with engine.connect() as conn:
            create_table_sql = """
            CREATE TABLE IF NOT EXISTS venue_staff_relation (
                id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
                venue_id INT NOT NULL COMMENT '场馆ID',
                staff_id INT NOT NULL COMMENT '工作人员ID（用户ID）',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                UNIQUE KEY unique_venue_staff (venue_id, staff_id),
                FOREIGN KEY (venue_id) REFERENCES venues(id),
                FOREIGN KEY (staff_id) REFERENCES users(id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='场馆工作人员关联表';
            """
            conn.execute(text(create_table_sql))
            conn.commit()
            print("venue_staff_relation 表创建完成！")
            
    except Exception as e:
        print(f"创建表失败: {e}")

if __name__ == "__main__":
    create_venue_staff_relation_table()
