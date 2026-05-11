import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = "mysql+pymysql://root:root@localhost/community_service"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def add_main_categories():
    db = SessionLocal()
    
    try:
        main_categories = [
            {
                "name": "问题类",
                "code": "problem",
                "description": "问题类反馈"
            },
            {
                "name": "建议类",
                "code": "suggestion",
                "description": "建议类反馈"
            },
            {
                "name": "投诉类",
                "code": "complaint",
                "description": "投诉类反馈"
            },
            {
                "name": "其他类",
                "code": "other_main",
                "description": "其他类反馈"
            }
        ]
        
        for category in main_categories:
            result = db.execute(text("SELECT * FROM feedback_categories WHERE code = :code"), {"code": category["code"]})
            existing = result.fetchone()
            
            if not existing:
                db.execute(
                    text("INSERT INTO feedback_categories (name, code, description, created_at) VALUES (:name, :code, :description, :created_at)"),
                    {"name": category["name"], "code": category["code"], "description": category["description"], "created_at": datetime.now()}
                )
                print(f"添加分类: {category['name']}")
            else:
                print(f"分类已存在: {category['name']}")
        
        db.commit()
        print("分类同步完成！")
        
    except Exception as e:
        db.rollback()
        print(f"错误: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    add_main_categories()